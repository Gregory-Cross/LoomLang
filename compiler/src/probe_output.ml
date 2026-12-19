(* Report completion only after the answer file has flushed and closed.
   If writing or closing fails, cleanup must preserve that first error. *)
let with_open_bin path write =
  let output = open_out_bin path in
  try
    let result = write output in
    flush output;
    close_out output;
    result
  with exn ->
    let backtrace = Printexc.get_raw_backtrace () in
    close_out_noerr output;
    Printexc.raise_with_backtrace exn backtrace
