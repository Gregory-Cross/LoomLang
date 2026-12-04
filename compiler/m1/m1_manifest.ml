open M1_data

type atom = string * string * string * string

module Atoms = Set.Make (struct
  type t = atom

  let compare = Stdlib.compare
end)

module Names = Set.Make (String)

let atom_json (entry, source, role, time) =
  Arr [ Str entry; Str source; Str role; Str time ]

let refusal stage reason details = raise (Refusal (stage, reason, Obj details))

let refuse_atom stage reason atom =
  refusal stage reason [ ("atom", atom_json atom) ]

let protect_shape stage action =
  try action () with Invalid reason -> refusal stage reason []

let atom_set stage name document =
  let add atoms value =
    match value with
    | Arr [ Str entry; Str source; Str role; Str time ] ->
        let atom = (entry, source, role, time) in
        if entry = "" || not (List.mem source [ "i"; "ii"; "iii" ])
           || not (List.mem role [ "does"; "assumed"; "trusted" ])
           || not (List.mem time [ "build"; "load"; "run"; "each-evaluation" ])
        then refuse_atom stage ("invalid tuple in " ^ name) atom;
        if Atoms.mem atom atoms then
          refuse_atom stage ("duplicate tuple in " ^ name) atom;
        Atoms.add atom atoms
    | _ ->
        refusal stage ("expected a four-string tuple in " ^ name)
          [ ("atom", value) ]
  in
  List.fold_left add Atoms.empty (arr (field name document))

let require_subset stage reason required available =
  match Atoms.min_elt_opt (Atoms.diff required available) with
  | None -> ()
  | Some atom -> refuse_atom stage reason atom

let inventories = [ "root_requests"; "use_once_consumed"; "use_once_made" ]

let require_field stage name expected actual =
  if not (equal expected (field name actual)) then
    refusal stage ("unexpected " ^ name) [ ("field", Str name) ]

let require_keys stage expected actual =
  let keys document = List.sort String.compare (List.map fst (fields document)) in
  if keys expected <> keys actual then refusal stage "unexpected manifest fields" []

let require_header stage expected actual =
  require_keys stage expected actual;
  List.iter
    (fun name -> require_field stage name (field name expected) actual)
    ([ "format"; "layer"; "subject" ] @ inventories)

let make_manifest layer subject entries metadata =
  Obj
    ([ ("entries", Arr (List.map atom_json (Atoms.elements entries)));
       ("format", Str "M1-manifest-1");
       ("layer", Str layer);
       ("subject", subject) ]
    @ metadata)

let meaning ~subject ~profile ~operations =
  let does entry = (entry, "i", "does", "run") in
  let descriptor name = ("descriptor:" ^ name, "ii", "assumed", "run") in
  let trusted entry = (entry, "iii", "trusted", "each-evaluation") in
  let profile_descriptor =
    match profile with
    | "b2-pair" | "b3-pair" -> descriptor profile
    | _ -> raise (Invalid ("unsupported M1 descriptor profile " ^ profile))
  in
  let operation = function
    | "local" -> does "event:local-read"
    | "literal" -> does "event:literal-read"
    | "call" -> does "event:ordinary-call"
    | tag -> raise (Invalid ("unsupported M1 operation " ^ tag))
  in
  let premises =
    [ trusted "admit:natural-handle";
      descriptor "H0";
      descriptor "K0";
      profile_descriptor;
      does "event:top-entry";
      does "export:b";
      trusted "grant:W-and-C-present";
      does "meter:paired-work-construction";
      does "observe:linked-exact";
      does "observe:ordinary";
      does "schedule:serial-root/no-external-interruption";
      does "work-allowance-stop" ]
  in
  let entries = Atoms.of_list (premises @ List.map operation operations) in
  make_manifest "meaning" (Str subject) entries
    (List.map (fun name -> (name, Arr [])) inventories)

let tracking_names stage document =
  let name = "tracking_settled_never" in
  let add names value =
    let member = str value in
    if Names.mem member names then
      refusal stage "duplicate tracking declaration" [ ("member", value) ];
    Names.add member names
  in
  List.fold_left add Names.empty (arr (field name document))

let artefact ~meaning ~representation =
  let stage = "Represent.closure" in
  protect_shape stage (fun () ->
      require_field stage "format" (Str "M1-representation-contract-1") representation;
      require_field stage "choice" (Str "boxed-naturals-C") representation;
      require_field stage "retain_all_meaning_guards" (Bool true) representation;
      let carry name =
        let value = field name meaning in
        require_field stage name value representation;
        (name, value)
      in
      let entries =
        Atoms.union (atom_set stage "entries" meaning)
          (atom_set stage "required_extras" representation)
      in
      let tracking = Names.elements (tracking_names stage representation) in
      make_manifest "artefact" (field "subject" meaning) entries
        (("tracking_settled_never", Arr (List.map (fun name -> Str name) tracking))
        :: List.map carry inventories))

let check_meaning ~computed ~candidate ~bound =
  let stage = "Manifest.bound" in
  protect_shape stage (fun () ->
      let entries = atom_set stage "entries" candidate in
      let allowed = atom_set stage "meaning_allow" bound in
      require_subset stage "meaning tuple lacks permission" entries allowed;
      let expected = atom_set stage "entries" computed in
      require_subset stage "missing computed meaning tuple" expected entries;
      require_subset stage "unexpected meaning tuple" entries expected;
      require_header stage computed candidate;
      List.iter (fun name -> require_field stage name (field name computed) bound) inventories)

let check_closure ~meaning ~representation ~candidate =
  let stage = "Represent.closure" in
  protect_shape stage (fun () ->
      let expected = artefact ~meaning ~representation in
      let entries = atom_set stage "entries" candidate in
      require_subset stage "missing required artefact tuple"
        (atom_set stage "entries" expected) entries;
      require_header stage expected candidate;
      if not (Names.equal (tracking_names stage expected) (tracking_names stage candidate))
      then
        refusal stage "unexpected tracking declarations"
          [ ("field", Str "tracking_settled_never") ])

let check_extra_fit ~meaning ~candidate ~bound =
  let stage = "Represent.bound" in
  protect_shape stage (fun () ->
      let extras =
        Atoms.diff (atom_set stage "entries" candidate) (atom_set stage "entries" meaning)
      in
      require_subset stage "artefact tuple lacks permission" extras
        (atom_set stage "artefact_extra_allow" bound);
      List.iter (fun name -> require_field stage name (field name candidate) bound) inventories)
