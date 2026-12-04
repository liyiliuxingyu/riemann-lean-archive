import Lean
import Lean.Replay

open Lean

abbrev Constants := Std.HashMap Name ConstantInfo

def roots : List Name :=
  [`Formalism.VW.gammaFactor_ne_zero, `Formalism.VW.critLine, `Formalism.VW.rh_of_every]

def insertModule (constants : Constants) (file : String) (allowReplacement : Bool) : IO Constants := do
  let (data, _) ← readModuleData ⟨file⟩
  let mut result := constants
  for ci in data.constants do
    if result.contains ci.name && !(allowReplacement && ci.name == `Formalism.VW.gammaFactor_ne_zero) then
      throw <| IO.userError s!"duplicate project declaration: {ci.name}"
    result := result.insert ci.name ci
  return result

partial def closeProof (base : Environment) (all : Constants) (chosen : Constants)
    (name : Name) : IO Constants := do
  if (base.find? name).isSome || chosen.contains name then return chosen
  let some ci := all[name]? | throw <| IO.userError s!"unresolved project constant: {name}"
  if ci.isUnsafe || ci.isPartial then throw <| IO.userError s!"partial or unsafe declaration: {name}"
  match ci with
  | .thmInfo _ | .defnInfo _ => pure ()
  | _ => throw <| IO.userError s!"unexpected project declaration kind (expected theorem or def): {name}"
  let mut result := chosen.insert name ci
  for dependency in ci.getUsedConstantsAsSet do
    result ← closeProof base all result dependency
  return result

def verify (base : Environment) (all : Constants) (variant : String) : IO Unit := do
  let mut chosen : Constants := {}
  for n in roots do
    if (base.find? n).isSome then throw <| IO.userError s!"root already present: {n}"
    chosen ← closeProof base all chosen n
  IO.eprintln s!"{variant}: {chosen.size} project declarations selected for kernel checking"
  let env ← base.replay chosen
  IO.eprintln s!"{variant}: kernel replay completed"
  let ctx : Core.Context := {fileName := "<kernel replay>", fileMap := default}
  let mut rows := #[]
  for n in roots do
    let some (.thmInfo info) := env.toKernelEnv.find? n | throw <| IO.userError s!"missing theorem after replay: {n}"
    let axs ← (collectAxioms n : CoreM (Array Name)).toIO' ctx {env}
    let axs := (axs.map toString).qsort (· < ·)
    unless axs.toList.all (fun ax => ["Classical.choice", "Quot.sound", "propext"].contains ax) do
      throw <| IO.userError s!"unexpected axiom in {n}: {axs}"
    rows := rows.push <| Json.mkObj [("name",toJson n.toString), ("type",toJson (reprStr info.type)),
      ("universe_parameters",toJson (reprStr info.levelParams)), ("axioms",toJson axs)]
  IO.println <| (Json.mkObj [("case",toJson variant), ("project_constants_replayed",
    toJson ((chosen.toList.toArray.map (fun e => e.1.toString)).qsort (· < ·))), ("theorems",toJson rows)]).compress

def main (args : List String) : IO Unit := do
  let inspectOnly := args.contains "--inspect-only"
  let [every, right, crit, helper] := args.filter (· != "--inspect-only") | throw <| IO.userError "expected EveryCharacter, RhOfRight, CritLine, and candidate GammaFactor oleans"
  initSearchPath (← findSysroot)
  let mut frozen : Constants := {}
  for file in [every, right, crit] do frozen ← insertModule frozen file false
  let revised ← insertModule frozen helper true
  if inspectOnly then
    let name := `Formalism.VW.gammaFactor_ne_zero
    let some (.thmInfo before) := frozen[name]? | throw <| IO.userError "missing baseline theorem"
    let some (.thmInfo after) := revised[name]? | throw <| IO.userError "missing candidate theorem"
    IO.println <| (Json.mkObj [("theorem",toJson name.toString),
      ("baseline_type",toJson (reprStr before.type)), ("candidate_type",toJson (reprStr after.type)),
      ("baseline_universe_parameters",toJson (reprStr before.levelParams)),
      ("candidate_universe_parameters",toJson (reprStr after.levelParams)),
      ("structural_type_equality",toJson (before.type == after.type)),
      ("proof_expr_identical",toJson (before.value == after.value))]).compress
    return
  let external := (← IO.getEnv "GRH_REPLAY_EXTERNAL").getD "Mathlib"
  let base ← importModules #[{module := external.toName}] {} (trustLevel := 0)
  IO.eprintln s!"Lean {Lean.versionString}, loaded external module {external}"
  verify base frozen "frozen-CritLine"
  verify base revised "frozen-CritLine-with-compiled-candidate-GammaFactor"
