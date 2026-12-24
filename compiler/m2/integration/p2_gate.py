"""The one way from a wire of E2, E3 or E4 to the bytes that may be sent. Every other answer than Match is withheld.

One kind of run has no Match: a program of E3 with a ground of its own. Nothing of it is compiled, so there is no record to
compare. Its answer is OnlyReports, a kind of its own. The row, the manifest and the judge here must all three say it. E4 is not there yet: its
first gated launch allows Match only, so such a program of E4 is withheld.

The caller hands over what it has: bytes, the frozen row, the manifest and the bytes of the locked image. It hands over no
answer and no digest that it made itself. What each byte string must be comes from the row, which was frozen before the
build, and from the manifest. An exception, like an answer of type Withheld, releases nothing.

One thing stays open by design. The record is what the build says that it compiled, and the manifest is what ties it to the
image. Nothing here reads the image's own code, so an image that was made from another program than its record says is not
found here. The comparison of its output with the frozen stream is what can show that.
"""

from dataclasses import dataclass
from hashlib import sha256
import re

import p2_receive_e3 as e3
from p2_receive import LACKS, Enter, Offer, Report, Several, judge, read
from p2_resolve import Budget, Capped, keeps, resolve
from p2_verify import Answer, BuildExport, ByteBinding, ExpectedPurchase, Limits, Match, verify_before_entry


LIMITS = Limits(items=10_000_000, text_bytes=100_000_000, record_bytes=32_000_000, mismatch_bytes=64_000_000, start_bytes=16_000_000)
MODES = ("production", "development")
NO_RECORD = "none: the program has a ground, so its image only reports"
ONLY_MATCH = ("a4-pair",)  # whose first gated launch is still to come


@dataclass(frozen=True)
class Release(Answer):
    """Send frame to the child of this image, and nothing else. answer is what the image must say to it."""

    frame: bytes
    image: str
    answer: object
    purchase: ExpectedPurchase


@dataclass(frozen=True)
class OnlyReports(Answer):
    """Send frame to the child of this image. It is no Match: the image has no program, and answer is the report or the count that it must give."""

    frame: bytes
    image: str
    answer: object
    identity: str


@dataclass(frozen=True)
class Withheld(Answer):
    """Nothing is sent. It has no member frame. detail is the answer of the part that stopped the way, or None."""

    part: str  # row, build, receiver, verifier, judge, image or limit. image: it can't do yet what reason names.
    reason: str
    detail: object = None


class _Stop(Exception):
    pass


def _need(good, part, reason, detail=None):
    if not good:
        raise _Stop(Withheld(part, reason, detail))


def _digest(value):
    return type(value) is str and re.fullmatch("[0-9a-f]{64}", value) is not None


def _file(row, name, raw):
    """The bytes that the frozen row names, with the row's own size and digest."""
    binding = row.get(name)
    _need(type(binding) is dict and type(binding.get("bytes")) is int and _digest(binding.get("sha256")), "row", "no binding of " + name)
    _need(type(raw) is bytes and len(raw) == binding["bytes"] and sha256(raw).hexdigest() == binding["sha256"], "row", "other bytes than the row's " + name)
    return ByteBinding(raw, binding["bytes"], binding["sha256"])


def _purchase(row, start, frame, record, manifest, approved, image):
    _need(type(row) is dict and type(manifest) is dict, "row", "no row or no manifest")
    _need(type(row.get("profile")) is str and (row["profile"] in LACKS or row["profile"] in e3.PROFILES), "row", "no profile of E2, E3 or E4")
    texts = [row.get(name) for name in ("suite", "fixture_key", "variant", "observer", "build_mode")]
    _need(all(type(text) is str and text for text in texts), "row", "no name of its own")
    _need(row["build_mode"] in MODES, "row", "no mode of a build")
    source, offered = _file(row, "source", start), _file(row, "emitted_offer", frame)
    _need(_digest(approved) and image == approved, "build", "the locked image is not the approved one")
    built = [manifest.get(name) for name in ("source", "profile", "mode")]
    _need(built == [source.digest, row["profile"], row["build_mode"]], "build", "the manifest of another start, profile or mode")
    _need("plant" in manifest and manifest["plant"] is None, "build", "the manifest of a planted image")
    export = manifest.get("export")
    _need(row["profile"] not in ONLY_MATCH or not row.get("only_reports") and export != NO_RECORD, "row",
          "a program that its image only reports, and the first gated launch of this edition allows Match only")
    if row.get("only_reports") is True and row["profile"] in e3.PROFILES:
        _need(export == NO_RECORD, "build", "a record of a program that its image only reports")
        return ExpectedPurchase(" ".join(texts), row["profile"], source, "frozen emitted_offer", row["observer"], offered, None)
    _need(_digest(export), "build", "the manifest has no export")
    _need(type(record) is bytes and sha256(record).hexdigest() == export, "build", "other bytes than the manifest's export")
    return ExpectedPurchase(" ".join(texts), row["profile"], source, "frozen emitted_offer", row["observer"], offered,
                            BuildExport(image, ByteBinding(record, len(record), export)))


def _reported(wire, purchase, manifest):
    """The way without a record. What the verifier compares with the record is compared with the frozen offer and the start."""
    _need(type(wire) is bytes and wire == purchase.frame.data, "verifier", "other bytes than the frozen offer")
    offer = e3.read(wire)
    _need(type(offer) is e3.Offer, "receiver", "no correct document", offer)
    _need(offer.validated.observer == purchase.observer, "verifier", "another observer")
    _need(manifest.get("subject") == offer.validated.subject, "build", "the image was printed for another subject than its offer")
    program = resolve(purchase.start.data, purchase.profile, Budget(LIMITS.items, LIMITS.text_bytes))
    _need(keeps(wire, program.retained), "verifier", "the offer of another start")
    _need(e3.silent(offer, program.definitions), "judge", "a program that its image does not only report")
    answer = e3.judge(offer, program.entry, program.definitions)
    _need(type(answer) in (Report, Several), "judge", "no report of a program with a ground", answer)
    return answer


def release(*, wire, row, start, frame, record, manifest, approved, image):
    """Release, OnlyReports or Withheld. Ask for the type.

    wire      the bytes that the launcher is about to send
    row       the frozen row of this launch; start and frame are the bytes of its source and its emitted_offer
    record    the bytes that the build exported; manifest is what production_profile.edition returned
    approved  the image digest of the plan that edition() tied to that manifest
    image     the bytes of the locked file, read under the lock; their digest is made here
    """
    try:
        _need(type(image) is bytes, "build", "no bytes of the locked image")
        image = sha256(image).hexdigest()
        purchase = _purchase(row, start, frame, record, manifest, approved, image)
        if purchase.build is None:
            answer = _reported(wire, purchase, manifest)
            return OnlyReports(purchase.frame.data, image, answer, purchase.identity)
        # Each edition has a receiver and a judge of its own. The row's profile selects them, and no other is asked.
        receive, kind, decide = (e3.read, e3.Offer, e3.judge) if row["profile"] in e3.PROFILES else (read, Offer, judge)
        offer = receive(wire)
        _need(type(offer) is kind, "receiver", "no correct document", offer)
        result = verify_before_entry(offer.validated, purchase, LIMITS)
        _need(type(result) is Match and result.purchase is purchase, "verifier", "no Match", result)
        # The image carries the digest of its own subject and refuses an offer for another one. This comes after the Match: a
        # wrong export differs from the subject too, and then the verifier has to say what is wrong with it.
        _need(manifest.get("subject") == manifest["export"], "build", "the image was printed for another subject than its export")
        program = resolve(start, purchase.profile, Budget(LIMITS.items, LIMITS.text_bytes))
        answer = decide(offer, program.entry, program.definitions)
        _need(type(answer) is not e3.Unsupported, "image", "not supported yet: " + getattr(answer, "form", ""), answer)
        _need(type(answer) in (Enter, Report, Several), "judge", "no answer of a correct document", answer)
        # The other direction: a record of a program with a ground of its own is a record of nothing that runs, so it is no Match.
        _need(row["profile"] not in e3.PROFILES or not e3.silent(offer, program.definitions), "judge", "a program that its image only reports")
        return Release(result.purchase.frame.data, image, answer, purchase)
    except _Stop as stopped:
        return stopped.args[0]
    except (Capped, MemoryError, OverflowError, RecursionError) as error:
        return Withheld("limit", type(error).__name__)