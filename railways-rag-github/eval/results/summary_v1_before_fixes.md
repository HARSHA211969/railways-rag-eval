# Evaluation results

## Retrieval (no LLM)

| Setup | hit@5 | MRR | outdated doc on top (version traps) |
|---|---|---|---|
| dense | 91% | 0.78 | 4/6 |
| sparse | 93% | 0.86 | 4/6 |
| hybrid | 92% | 0.84 | 4/6 |
| hybrid_rerank | 95% | 0.86 | 4/6 |

## Answers (LLM + LLM judge)

| Setup | n | correct | faithful | keyword | refusal ok | version traps correct |
|---|---|---|---|---|---|---|
| hybrid_rerank | 82 | 84% | 91% | 64% | 98% | 50% |

## Correct by category

| Setup | conflict | fact | history | multi_hop | train_specific | unanswerable | version_trap |
|---|---|---|---|---|---|---|---|
| hybrid_rerank | 33% | 90% | 67% | 100% | 100% | 83% | 50% |

## Failures to inspect (18)

- **hybrid_rerank / q01** (version_trap): I cancel a confirmed ticket 6 hours before the train's scheduled departure. How much refund do I get?  
  correct=0 faithful=1. The system answer gives a 50% refund based on the 2015 rule, which contradicts the reference's current rule of no refund for cancellations less than 8 hours before departure.
- **hybrid_rerank / q02** (version_trap): If I cancel a confirmed ticket 20 hours before departure, what is deducted?  
  correct=0 faithful=1. System answers with a 25% cancellation charge, which is outdated, whereas the reference states a 50% charge under the 2026 rules
- **hybrid_rerank / q03** (version_trap): What is deducted if I cancel a confirmed ticket 60 hours before departure?  
  correct=0 faithful=1. The system answer incorrectly applies the specific Vande Bharat Sleeper Express rules (50% deduction) to a general ticket query, whereas the reference answer indicates the general rule is 25% deduction under the March 2026 rules.
- **hybrid_rerank / q04** (version_trap): I cancel a confirmed ticket 10 hours before departure. How much is deducted?  
  correct=1 faithful=0. The system cites the 2015 rules instead of the current 2026 rules specified in the reference, and the 2015 sources provided do not support the claim that 10 hours falls into the 50% deduction band (they specify 12-48 hours for 25% and <12-4 hours for 50%, creating a conflict or gap that the system ignores).
- **hybrid_rerank / q07** (fact): When do the revised 72/24/8-hour cancellation rules take effect?  
  correct=0 faithful=1. The system answer incorrectly states the rules take effect on January 16, 2026, whereas the reference answer and Source [1] indicate the revised 72/24/8-hour rules roll out in phases between April 1 and April 15, 2026.
- **hybrid_rerank / q12** (history): Under the 2015 rules, what was deducted for cancelling a confirmed ticket between 48 and 12 hours before departure?  
  correct=0 faithful=0. The system incorrectly states that a minimum flat charge applies between 48 and 12 hours, whereas the sources indicate a 25% deduction (subject to minimum charge) for that period, and the specific flat amounts listed are for cancellations more than 48 hours in advance.
- **hybrid_rerank / q13** (conflict): What is the minimum cancellation charge for a confirmed sleeper class ticket?  
  correct=0 faithful=1. The system answer cites the pre-revised 2015 rate of Rs 60, whereas the reference and the revised rules in the source specify Rs 120.
- **hybrid_rerank / q14** (fact): What is the minimum cancellation charge for a confirmed AC First Class / Executive Class ticket?  
  correct=0 faithful=0. The system answer incorrectly states the charge as Rs 120 (which is the pre-revised rate or for a different class in some contexts, but specifically contradicts the revised rule in Source [1] and [4] which lists Rs 240 for 1st AC/Executive), and thus is not faithful to the sources which clearly state Rs 240 for the revised rules.
- **hybrid_rerank / q17** (fact): What is the minimum cancellation charge for a confirmed second class (2S) ticket?  
  correct=0 faithful=1. The system answer incorrectly states the minimum cancellation charge for 2S is Rs 200, whereas the reference answer and the primary source [1] (Revised Refund Rules) indicate it is Rs 60 (Source [2] appears to contain an error or refers to a different context, but the official rule in [1] is the standard reference for general 2S tickets, and the grader notes explicitly flag the conflict with the reference).
- **hybrid_rerank / q22** (fact): Until when can a partially confirmed ticket be cancelled under the 2015 rules?  
  correct=0 faithful=1. The system answer incorrectly states the 2015 rule allows cancellation up to two hours after departure, whereas the reference and Source [1] state it is up to half an hour before scheduled departure.
- **hybrid_rerank / q30** (train_specific): For Vande Bharat Sleeper, what happens if I don't cancel or file a TDR before the deadline?  
  correct=1 faithful=0. The system answer incorrectly states the effective date as 19 January 2026, whereas the sources explicitly state the rules came into force on 16 January 2026.
- **hybrid_rerank / q34** (fact): Who signed the Refund Amendment Rules 2026 notification?  
  correct=0 faithful=1. The system answer identifies Praveen Kumar, who signed the circular, whereas the reference answer identifies Shivendra Shukla, who signed the notification, making the answers different.
- **hybrid_rerank / q39** (fact): How late must the train be for a confirmed Tatkal ticket to get a refund?  
  correct=0 faithful=1. The system failed to identify the relevant rule regarding train delays (which is present in the sources, specifically Source [5] implying refund conditions for non-attachment/diverted routes, though the specific '3 hours' rule is often associated with general refund rules not explicitly detailed in the provided snippets, the system's refusal is incorrect because the reference answer exists and the sources contain related refund conditions, but more importantly, the system claimed it couldn't find the info while the reference provides a specific answer that is typically found in such documents; however, looking closely at Source [5], it lists conditions for refunds like 'non attachment of coach' but does not explicitly state the '3 hours delay' rule in the provided text. Wait, let me re-read Source [5]. It lists conditions iii, iv, v. It does not explicitly state 'if train is delayed by 3 hours'. Source [3] talks about cancellation times. Source [1] says no refund on cancellation. The reference answer says 'More than 3 hours'. Is this in the sources? Source [5] mentions 'If the train is to run on a diverted route...'. It does not explicitly mention the 3-hour delay rule in the provided text snippets. However, usually, if the reference answer is specific and the system says 'not found', and the text *doesn't* contain it, the system is faithful. But is it correct? If the information is truly not in the sources, the system should decline. The reference answer provides the ground truth. If the ground truth is not in the sources, the system's refusal is 'correct' in the sense that it didn't hallucinate, but the grading criteria says: 'If the reference says the information is not in the documents, correct = 1 only if the system also declines.' Here the reference *does* give an answer. This implies the answer *should* be derivable or is the ground truth. If the system says 'not found' but the answer is actually in the docs (or should be), it's incorrect. Let's look at Source [5] again. It lists conditions for refund. It does not list 'delay > 3 hours'. Source [3] is about cancellation. Source [1] is about Tatkal features. It seems the specific '3 hour delay' rule is NOT in the provided sources. Therefore, the system's refusal is faithful. Is it correct? The reference answer is the ground truth. If the ground truth is not in the sources, the system cannot be expected to know it from the sources. However, the prompt asks to grade if the system answer gives the same essential answer as the reference. The reference says 'More than 3 hours'. The system says 'I couldn't find this'. These are different. So correct = 0. Faithful = 1 because the claim 'I couldn't find this' is true relative to the provided sources (the specific 3-hour rule is not explicitly written in the snippets provided).
- **hybrid_rerank / q46** (fact): How many Tatkal tickets can an IRCTC web service agent book per train per day?  
  correct=1 faithful=0. The system answer is correct but not faithful because Source [1] (the 2019 scheme) does not contain the specific rule limiting web service agents to one ticket per train per day; that rule is only found in Source [2] (the 2016 press release), so citing [1] for this specific claim is unsupported.
- **hybrid_rerank / q59** (fact): What is the penalty if I'm caught with unbooked luggage above the free allowance?  
  correct=1 faithful=0. The system answer incorrectly claims a minimum charge of Rs 50 for unbooked luggage, which is not supported by Source [2] (the Rs 50 minimum applies to dogs in Sources [4] and [5]).
- **hybrid_rerank / q61** (fact): What is the largest trunk or suitcase I can keep in the passenger compartment?  
  correct=1 faithful=0. The system answer correctly identifies the general limit but includes a specific dimension (55 cm x 45 cm x 22.5 cm) for AC-3 tier/AC chair car compartments that is not present in the provided sources.
- **hybrid_rerank / q76** (conflict): Do senior citizens get a concession on rail fares?  
  correct=0 faithful=1. The system answer incorrectly states that senior citizens are currently entitled to a concession, whereas the reference answer explicitly states they are not included in the official 2025 concession rules, making the system's conclusion factually incorrect relative to the reference.
- **hybrid_rerank / q82** (unanswerable): What are the rules for carrying an electric scooter on a train?  
  correct=0 faithful=1. The reference answer states the information is not in the documents, but the system answer provides specific rules found in Source [4], making it incorrect relative to the reference's stance of unavailability.
