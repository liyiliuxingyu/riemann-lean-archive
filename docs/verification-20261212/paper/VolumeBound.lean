import Lean

set_option autoImplicit false

/-!
Algebraic step only, conditional on the two height bounds and dimension/index estimates.
No project modules or external packages are imported. Y denotes m times the remainder,
u bounds (D - n)/D, h bounds -H, and K bounds 2δ/D.
-/
open Lean.Grind
namespace VolumeComparison

variable {R : Type} [CommRing R]

section
variable [LE R] [LT R] [Std.IsLinearOrder R]
  [Std.LawfulOrderLT R] [OrderedRing R]

theorem eliminate (D n s P H Y F M h K u δ direct inverse : R)
    (dimension : n + s = D) (positive : 0 < D)
    (missing : 0 ≤ s) (gap : s ≤ D*u) (small : u < 1)
    (unitHeight : 0 ≤ inverse + 2*direct)
    (inverseBound : inverse ≤ 2*D*(P-H))
    (directBound : direct ≤ n*(H-Y+F) + 2*δ + s*M)
    (cost : 2*δ ≤ D*K) (main : -H ≤ h)
    (extra : 0 ≤ M+h) (budget : 0 ≤ P+K+u*(M+h)) :
    (1-u)*(Y-F) ≤ P+K+u*(M+h) := by
  have height : 0 ≤ 2*D*(P-H) + 2*(n*(H-Y+F) + 2*δ + s*M) := by grind
  have g := OrderedRing.mul_le_mul_of_nonneg_left main missing
  have e := OrderedRing.mul_le_mul_of_nonneg_right gap extra
  have identity :
      2*D*(P-H) + 2*(n*(H-Y+F) + 2*δ + s*M) + 2*(D*K - 2*δ) +
      2*(s*h - s*(-H)) + 2*(D*u*(M+h) - s*(M+h))
        = 2 * (D*(P+K+u*(M+h)) - n*(Y-F)) := by grind
  have upper : n*(Y-F) ≤ D*(P+K+u*(M+h)) := by grind
  have slope : 0 ≤ 1-u := by grind
  by_cases hy : 0 ≤ Y-F
  · have low : D*(1-u) ≤ n := by grind
    have lower := OrderedRing.mul_le_mul_of_nonneg_right low hy
    apply Classical.byContradiction
    intro hbad
    have strict : 0 < (1-u)*(Y-F) - (P+K+u*(M+h)) := by grind
    have prod := OrderedRing.mul_pos positive strict
    have scale : D*((1-u)*(Y-F) - (P+K+u*(M+h))) =
        D*(1-u)*(Y-F) - D*(P+K+u*(M+h)) := by grind
    grind
  · have hn : Y-F ≤ 0 := by grind
    have hz := OrderedRing.mul_le_mul_of_nonneg_left hn slope
    grind

end

-- Combine the m individual estimates, keeping the coefficient of the chain scalar.
-- Here k*rOverK = r, m*k*B₀ = B, m*k*U = H and X represents x^999.
theorem chain (m k r t rOverK B₀ B U H X : R)
    (ratio : k*rOverK = r) (err : m*k*B₀ = B) (bulk : m*k*U = H) :
    m*(3*r*B₀ + 10*m*X + k*(6*B₀-U)) + m*m*t*X =
      (3*rOverK+6)*B + (10+t)*m*m*X - H := by
  rw [← ratio, ← err, ← bulk]
  grind

end VolumeComparison

#print axioms VolumeComparison.eliminate
#print axioms VolumeComparison.chain
