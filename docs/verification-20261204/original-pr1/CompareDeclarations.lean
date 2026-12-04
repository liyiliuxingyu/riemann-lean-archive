import Lean

open Lean

-- Only compiler hygiene on bound-variable names is erased. BinderInfo,
-- constants, levels, type structure, metadata, and user-visible names remain.
partial def eraseBinderHygiene : Expr → Expr
  | .forallE name type body info =>
    .forallE name.eraseMacroScopes (eraseBinderHygiene type) (eraseBinderHygiene body) info
  | .lam name type body info =>
    .lam name.eraseMacroScopes (eraseBinderHygiene type) (eraseBinderHygiene body) info
  | .letE name type value body nonDep =>
    .letE name.eraseMacroScopes (eraseBinderHygiene type) (eraseBinderHygiene value)
      (eraseBinderHygiene body) nonDep
  | .app fn arg => .app (eraseBinderHygiene fn) (eraseBinderHygiene arg)
  | .mdata data body => .mdata data (eraseBinderHygiene body)
  | .proj typeName idx value => .proj typeName idx (eraseBinderHygiene value)
  | other => other

-- Usage: lean --run CompareDeclarations.lean baseline.olean candidate.olean
def main (args : List String) : IO Unit := do
  let [oldFile, newFile] := args
    | throw <| IO.userError "expected baseline and candidate .olean files"
  let (oldModule, _) ← readModuleData oldFile
  let (newModule, _) ← readModuleData newFile
  let mut added := #[]
  let mut removed := #[]
  let mut changedTypes := #[]
  let mut changedNormalizedTypes := #[]
  let mut changedValues := #[]
  let mut valuePairs := 0
  let mut changedLevels := #[]
  let mut changedTheoremStatus := #[]
  for name in newModule.constNames do
    if !oldModule.constNames.contains name then
      added := added.push name.toString
  for oldIndex in [:oldModule.constNames.size] do
    let name := oldModule.constNames[oldIndex]!
    let some newIndex := newModule.constNames.idxOf? name
      | removed := removed.push name.toString
        continue
    let before := oldModule.constants[oldIndex]!
    let after := newModule.constants[newIndex]!
    if !before.type.equal after.type then
      changedTypes := changedTypes.push name.toString
    if !(eraseBinderHygiene before.type).equal (eraseBinderHygiene after.type) then
      changedNormalizedTypes := changedNormalizedTypes.push name.toString
    if before.levelParams != after.levelParams then
      changedLevels := changedLevels.push name.toString
    if before.isTheorem != after.isTheorem then
      changedTheoremStatus := changedTheoremStatus.push name.toString
    match before.value? true, after.value? true with
    | some oldValue, some newValue =>
      valuePairs := valuePairs + 1
      if !oldValue.equal newValue then
        changedValues := changedValues.push name.toString
    | none, none => pure ()
    | _, _ => changedValues := changedValues.push name.toString
  IO.println (Json.mkObj [
    ("baseline_count", toJson oldModule.constNames.size),
    ("candidate_count", toJson newModule.constNames.size),
    ("baseline_only_names", toJson removed),
    ("candidate_only_names", toJson added),
    ("raw_type_different", toJson changedTypes),
    ("bound_name_hygiene_erased_type_different", toJson changedNormalizedTypes),
    ("universe_parameters_different", toJson changedLevels),
    ("theorem_status_different", toJson changedTheoremStatus),
    ("declarations_with_values_on_both_sides", toJson valuePairs),
    ("raw_value_expr_different", toJson changedValues)]).compress
