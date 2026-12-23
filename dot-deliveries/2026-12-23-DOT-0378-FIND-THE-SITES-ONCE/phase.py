"""Measurement-only staged source instrumentation, CPU seconds not installed builds."""
import pathlib,sys
p=pathlib.Path(sys.argv[1]);s=p.read_text()
def one(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
one('let serialize buffer record =\n  Buffer.clear buffer;', '''let timing_encode = ref 0. and timing_write = ref 0. and timing_start = ref 0. and timing_run = ref 0.
let serialize buffer record =
  let measurement = Sys.time () in
  Buffer.clear buffer;''')
one("  Buffer.contents buffer\nlet deliver chan bytes =\n  try output_string chan bytes; flush chan with Sys_error _ -> raise Delivery",'''  let result = Buffer.contents buffer in
  timing_encode := !timing_encode +. (Sys.time () -. measurement); result
let deliver chan bytes =
  let measurement = Sys.time () in
  try output_string chan bytes; flush chan;
      timing_write := !timing_write +. (Sys.time () -. measurement)
  with Sys_error _ -> raise Delivery''')
one('let emit out record =\n  let b = Buffer.create 2048 in','let emit out record =\n  let measurement = Sys.time () in\n  let b = Buffer.create 2048 in')
one("  if !strict_output then deliver out (Buffer.contents b) else output_string out (Buffer.contents b)","""  let bytes = Buffer.contents b in
  timing_encode := !timing_encode +. (Sys.time () -. measurement);
  if !strict_output then deliver out bytes else begin
    let measurement = Sys.time () in output_string out bytes;
    timing_write := !timing_write +. (Sys.time () -. measurement)
  end""")
one("      run s guard_calls call_plans observer out","      timing_run := Sys.time ();\n      run s guard_calls call_plans observer out")
one("  busy := true; strict_output := false;\n  match evaluate ~key ~observer document out with\n  | () -> busy := false","""  busy := true; strict_output := false;
  timing_start := Sys.time (); timing_run := 0.; timing_encode := 0.; timing_write := 0.;
  match evaluate ~key ~observer document out with
  | () ->
    let total = Sys.time () -. !timing_start in
    let pre = if !timing_run = 0. then total -. !timing_encode -. !timing_write else !timing_run -. !timing_start in
    Printf.eprintf "TIMING %.9f %.9f %.9f %.9f %.9f\\n%!" pre
      (total -. pre -. !timing_encode -. !timing_write) !timing_encode !timing_write total;
    busy := false""")
p.write_text(s)
