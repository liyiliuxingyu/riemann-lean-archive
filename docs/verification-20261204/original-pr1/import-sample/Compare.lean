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

-- This erased payload has the following concrete representation in Lean 4.33.1
-- (Lean/Util/CollectAxioms.lean). Refuse other versions or missing extensions.
unsafe def exportedAxioms (data : ModuleData) : IO (NameMap (Array Name)) := do
  if Lean.versionString != "4.33.1" then
    throw <| IO.userError s!"unsupported exportedAxiomsExt version {Lean.versionString}"
  let key := "_private.Lean.Util.CollectAxioms.0.Lean.exportedAxiomsExt".toName
  let blocks := data.entries.filter (fun entry => entry.1 == key)
  unless blocks.size == 1 do
    throw <| IO.userError s!"expected one exportedAxiomsExt entry block, found {blocks.size}"
  let mut result : NameMap (Array Name) := {}
  for item in blocks[0]!.2 do
    let (name, axioms) : Name × Array Name := unsafeCast item
    if result.contains name then
      throw <| IO.userError s!"duplicate axiom record for {name}"
    result := result.insert name axioms
  return result

def declarationKind : ConstantInfo → String
  | .axiomInfo _ => "axiom"
  | .defnInfo _ => "definition"
  | .thmInfo _ => "theorem"
  | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quotient"
  | .inductInfo _ => "inductive"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"

-- Usage: lean --run Compare.lean baseline.olean candidate.olean
unsafe def main (args : List String) : IO Unit := do
  let [oldFile, newFile] := args
    | throw <| IO.userError "expected baseline and candidate .olean files"
  let (oldModule, _) ← readModuleData oldFile
  let (newModule, _) ← readModuleData newFile
  let oldAxioms ← exportedAxioms oldModule
  let newAxioms ← exportedAxioms newModule
  let oldMissing := oldModule.constNames.filter (fun n => !oldAxioms.contains n)
  let newMissing := newModule.constNames.filter (fun n => !newAxioms.contains n)
  let mut names : NameSet := {}
  for name in oldModule.constNames ++ newModule.constNames do
    names := names.insert name
  for (name, _) in oldAxioms.toList ++ newAxioms.toList do
    names := names.insert name
  let mut axiomRecords := #[]
  let mut changedAxioms := #[]
  for name in names.toArray.qsort Name.lt do
    let before := oldAxioms.find? name
    let after := newAxioms.find? name
    -- The exporter sorts every axiom array by Name.lt. Preserve the actual
    -- record including its order, and distinguish no entry (null) from [].
    if before != after then
      changedAxioms := changedAxioms.push name.toString
    axiomRecords := axiomRecords.push (Json.mkObj [
      ("name", toJson name.toString),
      ("baseline", toJson (before.map (·.map Name.toString))),
      ("candidate", toJson (after.map (·.map Name.toString)))])
  let mut changedKinds := #[]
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
    let oldKind := declarationKind before
    let newKind := declarationKind after
    if oldKind != newKind then
      changedKinds := changedKinds.push (Json.mkObj [
        ("name", toJson name.toString), ("baseline", toJson oldKind), ("candidate", toJson newKind)])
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
    ("raw_value_expr_different", toJson changedValues),
    ("constant_info_kind_different", toJson changedKinds),
    ("baseline_missing_axiom_records", toJson (oldMissing.map Name.toString)),
    ("candidate_missing_axiom_records", toJson (newMissing.map Name.toString)),
    ("exported_axioms_different", toJson changedAxioms),
    ("exported_axiom_records", toJson axiomRecords)]).compress
