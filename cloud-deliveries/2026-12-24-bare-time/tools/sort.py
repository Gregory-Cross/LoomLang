"""Sort the functions of perf reports into the parts of the task. argv: folder, [functions shown]. Every function has one part; an unknown one is listed."""
import collections, pathlib, re, os, sys
S = pathlib.Path(os.environ["S"])
PARTS = {
 "prices": "a1_price order_quote a4_price bits width width_left",
 "comparing": "clamped a1_at_least a1_short refuse_work over",
 "paying": "event_step a1_step a1_tail commit prepare_stop due a1_ended attempt a1_transport a1_record strcmp fileno setmode finish_line jumped",
 "owners": "owner live a1_live a1_live_slot drop died expire release_slots count_slot a1_release discard discard_parts preflight name_content fields_ready retain_none form choose measure a1_bind extend a1_extension a1_move "
           "live_acquire live_release live_allocated live_freed live_backstop live_pool_close live_pool_release live_pool_acquire live_walk add inc debit negative m1_nat_clear part_room",
 "storage": "calloc malloc free cfree memset _int_malloc _int_free allocate_block a1_reserve a1_space unlink_chunk malloc_consolidate _int_free_merge_chunk _int_free_create_chunk tcache_calloc_clear",
 "numbers": "scan bit a1_bit range a4_reads nat_add nat_size_add nat_size_sub nat_sub_floor nat_compare limb order_digit compare arith reckon stage columns word padded write_kept nat_mul nat_size_mul divide moved nat_size_divmod nat_divmod divided apply "
            "nat_size_bits nat_bits amount_of nat_size_shl nat_size_shr nat_shl nat_shr m1_nat_width m1_nat_zero a4_printable m1_nat_copy allocate",
 "arguments": "a1_open a1_close pop_set find_set check_call argument landing a1_receive a1_return a1_jump a1_hand a1_carry a1_abandon a1_cell_name a1_cell_full",
 "choosing": "a1_match a1_fits a1_select a1_enter a1_entered a1_selected a1_matched look subject_line search_line ruled",
 "program text": "root", "start and end": "main"}
OF = {f: k for k, v in PARTS.items() for f in v.split()}
START = set("check_catalogue descend make_block enter_text find_text text_hash mixed content_hash enter_content walk_root choice_number valid valid_analysis valid_tag valid_copies valid_rules close_run walk meet stale install read_values read_natural "
            "m1_nat_parse by_length same_content natural_name trim is_natural children free_catalogue table_size enter peek read_frame string getc IO_getc _IO_getc fgetc@plt emit_utf8 blanks tuple take token compound catalogue".split())
def part(dso, f):
    f = re.sub(r"\.(constprop|part|isra|cold)\S*", "", f.split("@")[0]); g = re.sub(r"^(__GI_+|__libc_|__)", "", f); g = re.sub(r"_(evex|avx\w+|sse\w+|unaligned\w*|erms).*", "", g)
    if "kernel" in dso: return "kernel"
    if re.match(r"(definition|group)_\d+$", g): return "program text"
    return OF.get(f) or OF.get(g) or ("start and end" if f in START or g in START or "ld-linux" in dso else None)
def read(p):
    out = collections.Counter()
    for l in p.read_text().splitlines():
        m = re.match(r"\s*[\d.]+%\s+(\d+)\s+(\S+)\s+\[(.)\]\s+(\S+)", l)
        if m: out[m[2], m[4]] += int(m[1])
    return out
if __name__ == "__main__":
    F = S/sys.argv[1]; names = [p.stem for p in sorted(F.glob("*.txt"))]; data = {n: read(F/(n + ".txt")) for n in names}; tot = {n: sum(d.values()) for n, d in data.items()}
    parts = [*PARTS, "kernel", None]; unknown = collections.Counter()
    print("| part |", " | ".join(names), "| mean |\n|---|" + "---:|" * (len(names) + 1))
    for k in parts:
        v = [100 * sum(c for (d, f), c in data[n].items() if part(d, f) == k) / tot[n] for n in names]
        print("|", k or "not sorted", "|", " | ".join("%.1f" % x for x in v), "| %.1f |" % (sum(v) / len(v)))
    allf = collections.Counter()
    for n in names:
        for (d, f), c in data[n].items(): allf[d, f] += 100 * c / tot[n] / len(names)
    print()
    for (d, f), c in allf.most_common(int(sys.argv[2]) if len(sys.argv) > 2 else 40): print("| %s | %s | %s | %.1f |" % (f, part(d, f), " | ".join("%.1f" % (100 * data[n][d, f] / tot[n]) for n in names), c))
    print([x for x in allf.most_common() if part(*x[0]) is None][:25])
