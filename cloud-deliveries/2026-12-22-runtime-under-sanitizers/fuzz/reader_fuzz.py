"""libFuzzer on the reader and the run.  python reader_fuzz.py EDITION fuzz-asan|fuzz-msan SECONDS [--refuse] [--seed N] [--mode development]

--refuse: each document also fixes one allocation of the runtime, which is refused. The seeds are the offers of build.PROGRAMS, both observers,
and offers of reader_gen.py. The corpus stays in the scratch folder and is used again. A find is a file crash-* or leak-* or timeout-* there."""
import argparse, re, subprocess, sys, time
import build
import lab
import reader_gen


def main():
    a = argparse.ArgumentParser(); a.add_argument("edition", type=int); a.add_argument("config"); a.add_argument("seconds", type=int)
    a.add_argument("--refuse", action="store_true"); a.add_argument("--seed", type=int, default=1); a.add_argument("--mode", default="production")
    a.add_argument("--writes", default="400")
    a = a.parse_args()
    program = build.reader(a.edition, a.config, mode=a.mode)
    folder = build.OUT / f"corpus-E{a.edition}"
    finds = build.OUT / f"finds-E{a.edition}"
    seeds = build.OUT / f"seeds-E{a.edition}"
    for f in (folder, finds, seeds):
        f.mkdir(parents=True, exist_ok=True)
    for name, raw in build.programs(a.edition):
        for o in ("ordinary", "linked-exact"):
            (seeds / (name.replace("/", "-") + "-" + o)).write_bytes(lab.offer_of(raw, o, True)[:-1])
    reader_gen.seeds(a.edition, seeds, 300)
    argv = [program, folder, seeds, f"-max_total_time={a.seconds}", f"-seed={a.seed}", "-max_len=5000", "-timeout=60", "-rss_limit_mb=4000", "-malloc_limit_mb=2000",
            "-detect_leaks=1", "-print_final_stats=1", "-use_value_profile=1", f"-artifact_prefix={finds}/"]
    t0 = time.time()
    done = subprocess.run(argv, capture_output=True, env=dict(lab.ENV, READER_WRITES=a.writes, ASAN_OPTIONS=lab.ENV["ASAN_OPTIONS"].replace("detect_invalid_pointer_pairs=2:", ""),
                                                             MSAN_OPTIONS="exitcode=97:allocator_may_return_null=1", **({"READER_REFUSE": "1"} if a.refuse else {})))
    err = done.stderr.decode(errors="replace")
    runs = re.findall(r"stat::number_of_executed_units:\s+(\d+)", err)
    cover = re.findall(r"cov: (\d+) ft: (\d+) corp: (\d+)", err)
    print(f"E{a.edition} {a.config} {a.mode} refuse={a.refuse} seed={a.seed}: exit {done.returncode}, {runs} units, cov/ft/corpus {cover[-1] if cover else None}, {time.time()-t0:.0f} s", flush=True)
    if done.returncode:
        print("\n".join(l[:240] for l in err.splitlines() if "libFuzzer" not in l and "NEW" not in l and "REDUCE" not in l and "INFO" not in l)[-5000:])
    sys.exit(done.returncode != 0)


if __name__ == "__main__":
    main()
