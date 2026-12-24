import LoomE4
open LoomE4
set_option pp.fullNames false
#print axioms short_steps_enough
#print axioms bitwise_steps_enough
#print axioms div_exact
#print axioms divmod_attained
#print axioms fromPlaces_bits
#print axioms sizePass_places
#print axioms short_places
#print axioms run_exactly_one
#print axioms finishes_iff_covers
#print axioms digits_enough
#print axioms Euclid.solves
#print axioms Halves.solves
#print axioms Edition3.same_runs
#print axioms Edition3.same_record
#print axioms Edition3.same_entry
#print axioms Names.division_event
#print axioms Names.one_name_one_value
-- the premises can hold, and the lists aren't constant
#eval (shortSteps 3, ShortStep.places (shortSteps 3), fromPlaces 6 (ShortStep.places (shortSteps 3)), sizePass 4 6, sizePass 0 3)
example : bits 6 < bits 9 := by decide
-- R is not the greatest width of xor for equal widths: no x, y of width 3 give a result of width 3
example : ¬ ∃ x ∈ List.range 8, ∃ y ∈ List.range 8, bits x = 3 ∧ bits y = 3 ∧ bits (x ^^^ y) = 3 := by decide
example : xorHi 3 3 = 2 ∧ mulHi 1 3 = 3 := by decide
#check @LoomE4.run_exactly_one
#check @LoomE4.price_independent
#check @LoomE4.larger_allowance
#check @LoomE4.refused_agrees
#check @LoomE4.finishes_iff_covers
#check @LoomE4.account
#check @digits_inside
#check @Names.kth_value_formed
#check @Names.division_event
#check @Names.counter_counts
#check @Names.construction_is_cost
#check @Names.made_number_paid
#check @Names.one_name_one_value
#check @Names.held_cost_paid
#check @Names.core_decides
#check @Names.dead_stays_dead
#check @Names.two_ways_one_run
#check @Edition3.same_runs
#check @Edition3.same_run
#check @Edition3.same_entry
#check @Edition3.same_record
#check @Edition3.up_onto
#check @Halves.solves
#check @Euclid.solves
#check @computes_divmod
#check @shl_attained
#check @mul_attained
#check @shr_attained
#check @add_range
#print Solves
#print Finished
#print Names.Books
#print LoomE4.Runs
