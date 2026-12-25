#define WIN32_LEAN_AND_MEAN
#include <windows.h>

#include <fcntl.h>
#include <io.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include "live.h"

/* Match the launcher's bound on the framed byte stream. */
#define OFFER_BYTE_LIMIT 8000000u

typedef struct {
    const unsigned char *next, *end;
    unsigned char *text;
    const char *resource_error;
    m1_offer offer;
    m1_natural_entry *pool;
    m1_admission *admissions;
#ifdef LOOM_A2
    const char **slots;
    size_t slot_capacity;
#endif
#ifdef LOOM_A3
    m1_choice *declared;
    const char **builtin;
#endif
} wire;

static bool ready(void)
{
    char text[32];
    DWORD length = GetEnvironmentVariableA("LOOM_M1_READY", text, sizeof text);
    uintptr_t value = 0;
    if (!length || length >= sizeof text) return false;
    for (DWORD i = 0; i < length; ++i) {
        if (text[i] < '0' || text[i] > '9') return false;
        unsigned digit = (unsigned)(text[i] - '0');
        if (value > (UINTPTR_MAX - digit) / 10) return false;
        value = value * 10 + digit;
    }
    HANDLE pipe = (HANDLE)value;
    DWORD sent = 0;
    BOOL written = WriteFile(pipe, "R", 1, &sent, NULL);
    BOOL closed = CloseHandle(pipe);
    return written && sent == 1 && closed;
}

static void *grow(void *buffer, size_t *capacity, size_t item_size)
{
    if (*capacity > SIZE_MAX / 2) return NULL;
    size_t next = *capacity ? *capacity * 2 : 16;
    if (next > SIZE_MAX / item_size) return NULL;
    void *larger = realloc(buffer, next * item_size);
    if (larger) *capacity = next;
    return larger;
}

static m1_status read_frame(unsigned char **bytes, size_t *length, const char **why)
{
    size_t capacity = 0;
    int byte;
    while ((byte = fgetc(stdin)) != EOF && byte != '\n') {
        if (*length == OFFER_BYTE_LIMIT - 1) {
            *why = "child stdin exceeds transport byte limit";
            return M1_INCOMPLETE;
        }
        if (*length == capacity) {
            unsigned char *larger = grow(*bytes, &capacity, sizeof **bytes);
            if (!larger) {
                *why = "child stdin storage unavailable";
                return M1_INCOMPLETE;
            }
            *bytes = larger;
        }
        (*bytes)[(*length)++] = (unsigned char)byte;
    }
    if (byte == '\n' && fgetc(stdin) == EOF && !ferror(stdin) && *length)
        return M1_OK;
    if (ferror(stdin)) {
        *why = "child stdin read failed";
        return M1_INCOMPLETE;
    }
    *why = "expected one nonempty JSON frame followed by LF and EOF";
    return M1_INVALID;
}

static int peek(const wire *w)
{
    return w->next == w->end ? EOF : *w->next;
}

static bool take(wire *w, int byte)
{
    if (peek(w) != byte) return false;
    ++w->next;
    return true;
}

#ifdef LOOM_A2
/* Edition E2 tolerates these three bytes between tokens and around the root. */
static void blanks(wire *w)
{
    while (peek(w) == ' ' || peek(w) == '\t' || peek(w) == '\r') ++w->next;
}

static bool token(wire *w, int byte)
{
    blanks(w);
    return take(w, byte);
}
#define KEYED 0
#else
#define blanks(w) ((void)0)
#define token take
#define KEYED 0x7000 /* fixture_key, reading and statement */
#endif
#ifdef LOOM_A1
#define ESCAPES false /* the reference reader takes no string with an escape, in any edition */
#else
#define ESCAPES true
#endif

static bool digit(int byte)
{
    return byte >= '0' && byte <= '9';
}

static bool hex4(wire *w, unsigned *scalar)
{
    *scalar = 0;
    for (size_t i = 0; i < 4; ++i, ++w->next) {
        int c = peek(w);
        if (digit(c)) c -= '0';
        else if (c >= 'a' && c <= 'f') c -= 'a' - 10;
        else if (c >= 'A' && c <= 'F') c -= 'A' - 10;
        else return false;
        *scalar = (*scalar << 4) | (unsigned)c;
    }
    return true;
}

static bool escape(wire *w, unsigned *scalar)
{
    int c = peek(w);
    if (c == EOF) return false;
    ++w->next;
    switch (c) {
    case '"': case '\\': case '/': *scalar = (unsigned)c; return true;
    case 'b': *scalar = '\b'; return true;
    case 'f': *scalar = '\f'; return true;
    case 'n': *scalar = '\n'; return true;
    case 'r': *scalar = '\r'; return true;
    case 't': *scalar = '\t'; return true;
    case 'u':
        if (!hex4(w, scalar)) return false;
        if (*scalar >= 0xd800 && *scalar <= 0xdbff) {
            unsigned low;
            if (!take(w, '\\') || !take(w, 'u') || !hex4(w, &low) ||
                low < 0xdc00 || low > 0xdfff) return false;
            *scalar = 0x10000 + ((*scalar - 0xd800) << 10) + (low - 0xdc00);
        }
        return *scalar != 0 && !(*scalar >= 0xdc00 && *scalar <= 0xdfff);
    default: return false;
    }
}

static bool utf8_tail(wire *w, unsigned lead, unsigned *scalar)
{
    unsigned count, minimum;
    if (lead >= 0xc2 && lead <= 0xdf) {
        count = 1; minimum = 0x80; *scalar = lead & 0x1f;
    } else if (lead >= 0xe0 && lead <= 0xef) {
        count = 2; minimum = 0x800; *scalar = lead & 0x0f;
    } else if (lead >= 0xf0 && lead <= 0xf4) {
        count = 3; minimum = 0x10000; *scalar = lead & 0x07;
    } else return false;
    for (unsigned i = 0; i < count; ++i) {
        int c = peek(w);
        if (c < 0x80 || c > 0xbf) return false;
        ++w->next;
        *scalar = (*scalar << 6) | ((unsigned)c & 0x3f);
    }
    return *scalar >= minimum && *scalar <= 0x10ffff &&
           !(*scalar >= 0xd800 && *scalar <= 0xdfff);
}

static void emit_utf8(wire *w, unsigned scalar)
{
    if (scalar < 0x80) {
        *w->text++ = (unsigned char)scalar;
        return;
    }
    unsigned shift = 6, prefix = 0xc0;
    if (scalar >= 0x10000) { shift = 18; prefix = 0xf0; }
    else if (scalar >= 0x800) { shift = 12; prefix = 0xe0; }
    *w->text++ = (unsigned char)(prefix | (scalar >> shift));
    do {
        shift -= 6;
        *w->text++ = (unsigned char)(0x80 | ((scalar >> shift) & 0x3f));
    } while (shift);
}

static const char *string(wire *w)
{
    if (!token(w, '"')) return NULL;
    const char *start = (const char *)w->text;
    while (!take(w, '"')) {
        int c = peek(w);
        if (c < 0x20) return NULL;
        ++w->next;
        unsigned scalar = (unsigned)c;
        if (c == '\\') {
            if (!ESCAPES || !escape(w, &scalar)) return NULL;
        } else if (c >= 0x80 && !utf8_tail(w, (unsigned)c, &scalar)) return NULL;
        emit_utf8(w, scalar);
    }
    *w->text++ = '\0';
    return start;
}

static const char *natural(wire *w)
{
    blanks(w);
    if (!digit(peek(w))) return NULL;
    const char *start = (const char *)w->text;
    bool zero = peek(w) == '0';
    *w->text++ = *w->next++;
    if (zero && digit(peek(w))) return NULL;
    while (digit(peek(w))) *w->text++ = *w->next++;
    *w->text++ = '\0';
    return start;
}

typedef struct {
    const char *name;
    const char **text;
    bool (*read)(wire *);
} field;

#define COUNT(a) (sizeof (a) / sizeof (a)[0])

/* The caller's schemas have at most fifteen fields. An optional object may
   omit members. The fixed transport suffix has its own required ordering. */
static bool object(wire *w, const field *fields, size_t count, bool required,
                   size_t tail)
{
    unsigned seen = 0;
    size_t position = 0;
    if (!token(w, '{')) return false;
    if (!token(w, '}')) {
        do {
            const char *key = string(w);
            if (!key || !token(w, ':')) return false;
            size_t i = 0;
            while (i < count && strcmp(key, fields[i].name)) ++i;
            if (i == count || (seen & (1u << i)) ||
                ((i >= count - tail || position >= count - tail) && i != position))
                return false;
            seen |= 1u << i;
            ++position;
            if (fields[i].read) {
                if (!fields[i].read(w)) return false;
            } else {
                *fields[i].text = string(w);
                if (!*fields[i].text) return false;
            }
        } while (token(w, ','));
        if (!token(w, '}')) return false;
    }
#ifdef LOOM_A1
    if (count==15) return seen==0xfff || seen==(0xfff | KEYED);
#endif
    return !required || position == count;
}

static bool descriptors(wire *w)
{
    const field fields[] = {{"canonical", &w->offer.canonical, NULL},
                            {"hash", &w->offer.hash, NULL},
                            {"profile", &w->offer.profile, NULL}};
    return object(w, fields, COUNT(fields), true, 0);
}

#if defined LOOM_A1 && (!defined LOOM_A2 || defined LOOM_A3) /* a program of E2 has no scheduled stop: its schedule is a string */
static bool stop_selection(wire *w)
{
    return token(w, '[') && (w->offer.stop_definition = string(w)) && token(w, ',') &&
           (w->offer.stop_occurrence = string(w)) && token(w, ',') &&
           (w->offer.stop_visit = natural(w)) && token(w, ']');
}

/* The branch is apart, so the field table's own function is straight code. */
static bool schedule_fields(wire *w)
{
    const field fields[] = {{"after", &w->offer.stop_after, NULL},
                            {"cause", &w->offer.stop_cause, NULL},
                            {"selection", NULL, stop_selection}};
    return object(w, fields, COUNT(fields), true, 0);
}

static bool schedule(wire *w)
{
    blanks(w);
    if (peek(w) == '"') return (w->offer.schedule = string(w)) != NULL;
    return schedule_fields(w);
}
#endif

static bool context(wire *w)
{
    const field fields[] = {{"admission", &w->offer.admission, NULL},
                            {"admission_map", &w->offer.admission_map, NULL},
                            {"build", &w->offer.build, NULL},
                            {"descriptors", NULL, descriptors},
                            {"export", &w->offer.export_name, NULL},
                            {"program", &w->offer.program, NULL},
#if defined LOOM_A1 && (!defined LOOM_A2 || defined LOOM_A3)
                            {"schedule", NULL, schedule},
#else
                            {"schedule", &w->offer.schedule, NULL},
#endif
                            {"scope", &w->offer.scope, NULL}};
    return object(w, fields, COUNT(fields), true, 0);
}

static bool work(wire *w) { return (w->offer.work = natural(w)) != NULL; }
static bool construction(wire *w) { return (w->offer.construction = natural(w)) != NULL; }

static bool grant(wire *w)
{
    const field fields[] = {{"W", NULL, work}, {"C", NULL, construction}};
    return object(w, fields, COUNT(fields), false, 0);
}

static bool selection(wire *w)
{
    return token(w, '[') && (w->offer.select_definition = string(w)) && token(w, ',') &&
           (w->offer.select_occurrence = string(w)) && token(w, ',') &&
           (w->offer.select_visit = natural(w)) && token(w, ']');
}

static bool offered(wire *w)
{
    return token(w, '[') && (w->offer.offered = string(w)) && token(w, ']');
}

#ifdef LOOM_A3
/* The place after the last of `count` items, or NULL. */
static void *room(wire *w, void *items, size_t count, size_t *capacity, size_t item_size)
{
    if (count < *capacity) return items;
    items = grow(items, capacity, item_size);
    if (!items) w->resource_error = "child catalogue storage unavailable";
    return items;
}

/* An object, or a list of pairs, which alone can name a choice twice. */
static bool declarations(wire *w)
{
    size_t capacity = 0, *count = &w->offer.declared_count;
    blanks(w);
    bool pairs = peek(w) == '[';
    int close = pairs ? ']' : '}';
    if (!token(w, pairs ? '[' : '{')) return false;
    if (token(w, close)) return true;
    do {
        m1_choice one = {0};
        if ((pairs && !token(w, '[')) || !(one.name = string(w)) || !token(w, pairs ? ',' : ':') ||
            !(one.count = natural(w)) || (pairs && !token(w, ']'))) return false;
        void *larger = room(w, w->declared, *count, &capacity, sizeof *w->declared);
        if (!larger) return false;
        w->declared = larger;
        w->declared[(*count)++] = one;
    } while (token(w, ','));
    return token(w, close);
}

static bool builtin_pool(wire *w)
{
    size_t capacity = 0, *count = &w->offer.builtin_count;
    if (!token(w, '[')) return false;
    if (token(w, ']')) return true;
    do {
        const char *label = string(w);
        if (!label) return false;
        void *larger = room(w, w->builtin, *count, &capacity, sizeof *w->builtin);
        if (!larger) return false;
        w->builtin = larger;
        w->builtin[(*count)++] = label;
    } while (token(w, ','));
    return token(w, ']');
}
#else
static bool declarations(wire *w) { return token(w, '{') && token(w, '}'); }
#endif

#ifdef LOOM_A2
/* ["tuple",[label,...]]. The labels of all tuples lie in one array, in order. */
static bool tuple(wire *w, m1_natural_entry *entry)
{
    const char *tag;
    size_t *count = &w->offer.slot_count;
    if (!token(w, '[') || !(tag = string(w)) || strcmp(tag, "tuple") ||
        !token(w, ',') || !token(w, '[')) return false;
    entry->first = *count;
    if (!token(w, ']')) {
        do {
            const char *label = string(w);
            if (!label) return false;
            if (*count == w->slot_capacity) {
                void *larger = grow(w->slots, &w->slot_capacity, sizeof *w->slots);
                if (!larger) {
                    w->resource_error = "child catalogue storage unavailable";
                    return false;
                }
                w->slots = larger;
            }
            w->slots[(*count)++] = label;
        } while (token(w, ','));
        if (!token(w, ']')) return false;
    }
    entry->arity = *count - entry->first;
    return token(w, ']');
}
#endif

#ifdef LOOM_A3
/* The width is written beside the digits and must agree with them. The highest digit is 1, except in the single digit 0. */
static bool binary(const char *width, const char *digits)
{
    char text[32];
    size_t n = strspn(digits, "01");
    if (!n || digits[n] || (n > 1 && digits[n - 1] == '0')) return false;
    snprintf(text, sizeof text, "%zu", n);
    return !strcmp(width, text);
}

/* ["tuple",[label,...]], ["natural",width,digits] or ["case",choice,count,number,label]. */
static bool compound(wire *w, m1_natural_entry *entry)
{
    const unsigned char *next = w->next;
    unsigned char *text = w->text;
    const char *tag, *width, *payload;
    if (!token(w, '[') || !(tag = string(w))) return false;
    if (!strcmp(tag, "tuple")) {
        w->next = next;
        w->text = text;
        return tuple(w, entry);
    }
    if (!strcmp(tag, "natural"))
        return token(w, ',') && (width = natural(w)) && token(w, ',') && (entry->bits = string(w)) &&
               binary(width, entry->bits) && token(w, ']');
    if (strcmp(tag, "case") || !token(w, ',') || !(entry->choice = string(w)) || !token(w, ',') ||
        !(entry->count = natural(w)) || !token(w, ',') || !(entry->number = natural(w)) || !token(w, ',') ||
        !(payload = string(w)) || !token(w, ']')) return false;
    entry->first = w->offer.slot_count;
    entry->arity = 1;
    void *larger = room(w, w->slots, w->offer.slot_count, &w->slot_capacity, sizeof *w->slots);
    if (!larger) return false;
    w->slots = larger;
    w->slots[w->offer.slot_count++] = payload;
    return true;
}
#else
#define compound tuple
#endif

static bool catalogue(wire *w, bool pool)
{
    size_t capacity = 0;
    size_t *count = pool ? &w->offer.pool_count : &w->offer.admission_count;
    if (!token(w, '{')) return false;
    if (token(w, '}')) return true;
    do {
        const char *key = string(w);
        if (!key || !token(w, ':')) return false;
#ifdef LOOM_A2
        /* The runtime finds a repeated label, with the index that it needs anyway. */
        m1_natural_entry entry = {.key = key};
        blanks(w);
        if (pool && peek(w) == '[') {
            if (!compound(w, &entry)) return false;
        } else if (!(entry.decimal = pool ? natural(w) : string(w))) return false;
#else
        const char *value = pool ? natural(w) : string(w);
        if (!value) return false;
        for (size_t i = 0; i < *count; ++i) {
            const char *previous = pool ? w->pool[i].key : w->admissions[i].handle;
            if (!strcmp(key, previous)) return false;
        }
#endif
        if (*count == capacity) {
            void *old = pool ? (void *)w->pool : (void *)w->admissions;
            size_t size = pool ? sizeof *w->pool : sizeof *w->admissions;
            void *larger = grow(old, &capacity, size);
            if (!larger) {
                w->resource_error = "child catalogue storage unavailable";
                return false;
            }
            if (pool) w->pool = larger;
            else w->admissions = larger;
        }
#ifdef LOOM_A2
        if (pool) w->pool[*count] = entry;
        else w->admissions[*count] = (m1_admission){key, entry.decimal};
#else
        if (pool) w->pool[*count] = (m1_natural_entry){key, value};
        else w->admissions[*count] = (m1_admission){key, value};
#endif
        ++*count;
    } while (token(w, ','));
    return token(w, '}');
}

static bool pool(wire *w) { return catalogue(w, true); }
static bool admissions(wire *w) { return catalogue(w, false); }

#if defined LOOM_A1 && !defined LOOM_A3
static bool accept_code(wire *w) { return (w->offer.accept=natural(w))!=NULL; }
static bool reject_code(wire *w) { return (w->offer.reject=natural(w))!=NULL; }
static bool statement_fields(wire *w) {
    const field fields[]={{"text",&w->offer.statement,NULL},{"accept",NULL,accept_code},{"reject",NULL,reject_code}};
    return object(w,fields,3,true,0) && strcmp(w->offer.accept,w->offer.reject)!=0;
}
static bool statement(wire *w) {
    if (peek(w)=='n') return take(w,'n') && take(w,'u') && take(w,'l') && take(w,'l');
    return statement_fields(w);
}
#endif
static bool offer(wire *w)
{
    const char *format = NULL;
    const field fields[] = {{"batch", &w->offer.batch, NULL},
                            {"start", &w->offer.start, NULL},
                            {"context", NULL, context},
                            {"pool", NULL, pool},
                            {"admissions", NULL, admissions},
                            {"offered", NULL, offered},
                            {"grant", NULL, grant},
                            {"declarations", NULL, declarations},
                            {"selection", NULL, selection},
                            {"format", &format, NULL},
                            {"subject", &w->offer.subject_sha256, NULL},
                            {"observer", &w->offer.observer, NULL}
#ifdef LOOM_A3
                            ,{"builtin_pool", NULL, builtin_pool}
#elif defined LOOM_A1
                            ,{"fixture_key",&w->offer.fixture_key,NULL},
                            {"reading",&w->offer.reading,NULL},{"statement",NULL,statement}
#endif
    };
#ifdef LOOM_A1
    if (!object(w,fields,COUNT(fields),true,0) || (blanks(w),w->next!=w->end) ||
        strcmp(format,"M2-offer-1") || (w->offer.reading && strcmp(w->offer.reading,"metered"))) return false;
#else
    if (!object(w, fields, COUNT(fields), true, 3) || w->next != w->end ||
        strcmp(format, "M1-offer-1")) return false;
#endif
    w->offer.pool = w->pool;
    w->offer.admissions = w->admissions;
#ifdef LOOM_A2
    w->offer.slots = w->slots;
#endif
#ifdef LOOM_A3
    w->offer.declared = w->declared;
    w->offer.builtin = w->builtin;
#endif
    return true;
}

static int finish(m1_status status, const char *why, const m1_offer *decoded)
{
    live_send(status, decoded);
#ifdef LOOM_NOTE
    if (status == M1_DONE || status == M1_REPORT) return 5; /* a whole run without its record (a1_note.h) */
#endif
    if (status == M1_DONE || status == M1_REPORT) return 0;
    fprintf(stderr, "m1 child: %s\n", why ? why : "unexpected program status");
    if (status == M1_INCOMPLETE) return 3;
    if (status == M1_INJECTED) return 4;
    return 2;
}

int main(void)
{
    if (!ready()) return finish(M1_INCOMPLETE, "readiness pipe unavailable", NULL);
    if (_setmode(_fileno(stdin), _O_BINARY) < 0)
        return finish(M1_INCOMPLETE, "binary child stdin unavailable", NULL);

    unsigned char *bytes = NULL;
    size_t length = 0;
    const char *why = NULL;
    m1_status status = read_frame(&bytes, &length, &why);
    if (status != M1_OK) {
        free(bytes);
        return finish(status, why, NULL);
    }

    /* Each decoded string, including its NUL, fits within its quoted input
       span. Each natural takes at most its digits plus its following delimiter.
       Thus the wire byte count bounds the decoded text, even during a refusal. */
    unsigned char *text = malloc(length + 1);
    if (!text) {
        free(bytes);
        return finish(M1_INCOMPLETE, "decoded offer storage unavailable", NULL);
    }
    wire w = {.next = bytes, .end = bytes + length, .text = text};
    const m1_offer *decoded = NULL;
    if (!offer(&w)) {
        status = w.resource_error ? M1_INCOMPLETE : M1_INVALID;
        why = w.resource_error ? w.resource_error : "invalid M1-offer-1 envelope";
#ifdef LOOM_A4
        if (!w.resource_error) fprintf(stderr, "refused: %s\n", why); /* E4-e: exit 2 alone doesn't say that the document is refused */
#endif
    } else {
        decoded = &w.offer;
        status = m1_program_run(&w.offer, stdout, &why);
    }
    int exit_code = finish(status, why, decoded);
#ifdef LOOM_A2
    free(w.slots);
#endif
#ifdef LOOM_A3
    free(w.declared);
    free(w.builtin);
#endif
    free(w.admissions);
    free(w.pool);
    free(text);
    free(bytes);
    return exit_code;
}
