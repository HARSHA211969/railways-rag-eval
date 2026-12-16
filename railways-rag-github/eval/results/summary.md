# Evaluation results

## Retrieval (no LLM)

| Setup | hit@5 | MRR | outdated doc on top (version traps) |
|---|---|---|---|
| dense | 88% | 0.78 | 4/6 |
| sparse | 93% | 0.84 | 4/6 |
| hybrid | 92% | 0.83 | 4/6 |
| hybrid_rerank | 93% | 0.86 | 4/6 |
| v2_current | 100% | 0.92 | 2/6 |

## Answers (LLM + LLM judge)

| Setup | n | correct | faithful | keyword | refusal ok | version traps correct |
|---|---|---|---|---|---|---|
| hybrid_rerank | 82 | 84% | 91% | 64% | 98% | 50% |
| v2_current | 47 | 89% | 89% | 67% | 98% | 100% |

## Correct by category

| Setup | conflict | fact | history | multi_hop | train_specific | unanswerable | version_trap |
|---|---|---|---|---|---|---|---|
| hybrid_rerank | 33% | 90% | 67% | 100% | 100% | 83% | 50% |
| v2_current | 67% | 87% | 100% | - | 100% | - | 100% |

## Same 47 questions, side by side

| Setup | correct | faithful | version traps | conflicts |
|---|---|---|---|---|
| hybrid_rerank | 74% | 87% | 50% | 33% |
| v2_current | 89% | 89% | 100% | 67% |

## Failures to inspect (28)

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
- **v2_current / q07** (fact): When do the revised 72/24/8-hour cancellation rules take effect?  
  correct=0 faithful=1. The system answer incorrectly identifies the official effective date as January 16, 2026, whereas the reference answer and Source [1] specify the rollout period as April 1-15, 2026.
- **v2_current / q14** (fact): What is the minimum cancellation charge for a confirmed AC First Class / Executive Class ticket?  
  correct=1 faithful=0. The system answer correctly identifies the charge as Rs 240, but it is not faithful because it claims a 'March 2026 update' changed the time slabs to 72/24/8 hours, which is not supported by the provided sources (Source [1] lists 48/12/4 hours and no other source mentions a 2026 update to these specific slabs).
- **v2_current / q24** (train_specific): I cancel a confirmed Vande Bharat Sleeper ticket 30 hours before departure. What is deducted?  
  correct=1 faithful=0. The system answer incorrectly claims the 2015 rules were replaced by 'March 2026 rules' with a '72-hour/24-hour/8-hour' schedule, whereas the sources state the rules are effective January 2026 and define slabs as >72h, 72-8h, and <8h (no 24h slab).
- **v2_current / q39** (fact): How late must the train be for a confirmed Tatkal ticket to get a refund?  
  correct=0 faithful=1. The system failed to identify the relevant rule regarding train delays (which is typically found in the general refund rules or specific Tatkal clauses not fully excerpted here, but the reference implies it exists in the broader context or a missing part of the provided sources like the 2015 rules which usually contain delay provisions), whereas the reference provides a specific answer; however, since the provided sources [1]-[5] do not explicitly state the '3 hours' delay rule for Tatkal refunds (Source [1] says no refund on cancellation, Source [2] lists exceptions but the text is fragmented and doesn't clearly show the delay clause in the visible text, and Sources [3]-[5] are about Vande Bharat or general cancellation), the system's refusal is faithful to the *provided* text if the text is indeed missing, but the reference answer suggests the information *should* be there or is standard knowledge. Wait, looking closely at Source [2], it lists exceptions for refunds (diverted route, non-attachment, etc.) but the text provided is fragmented. If the '3 hours' rule is not in the provided text, the system is faithful. However, usually, these questions assume the source contains the answer. Let's re-read Source [2]. It lists 'iii', 'iv', 'v' but the text before 'iii' is cut off. The standard rule for Tatkal refund due to delay is indeed 3 hours. If the source text provided to the system *did not* contain this specific clause (which seems to be the case as the text is fragmented and doesn't show the delay clause explicitly in the snippet), then the system is faithful. But is it correct? The reference says 'More than 3 hours'. The system says 'I couldn't find this'. If the information is actually in the source but the system missed it, correct=0. If the information is NOT in the source, correct=1 (if system declines) or 0 (if system hallucinates). Here, the system declined. The reference gives an answer. This implies the answer *is* in the documents (or the reference is the ground truth). If the answer is in the documents, the system failed to find it, so correct=0. If the answer is NOT in the documents, the reference is wrong or based on external knowledge, but the prompt says 'Reference Answer' is the ground truth. Usually, in these tasks, if the Reference has an answer, the Source is expected to contain it. Let's assume the Source [2] or [4] contains the rule but it's not visible in the snippet or the system failed to extract it. Given the snippet for [2] is fragmented, it's possible the rule is there. However, based strictly on the *visible* text, the rule is not present. But 'correct' is judged against the Reference. If the Reference says X, and the System says 'Not found', and X is actually in the source, then the system is incorrect (failed to retrieve). If X is not in the source, the Reference is misleading, but typically 'correct' means 'matches reference'. If the system declines and the reference answers, they don't match. So correct=0. Faithful: The system claims it couldn't find it. Is that claim supported by the sources? If the sources don't contain it, yes. If they do, no. Looking at Source [2], it lists refund conditions. It does not explicitly show the '3 hours delay' clause in the provided text. Source [4] is about partial confirmation. Source [1] says no refund on cancellation. So, based on the *provided* text, the system is faithful. But is it correct? The reference says there is a rule. The system says no. They are different. So correct=0.
- **v2_current / q46** (fact): How many Tatkal tickets can an IRCTC web service agent book per train per day?  
  correct=1 faithful=0. The system answer is correct but not faithful because the specific rule limiting web service agents to one ticket per train per day is found in Source [2] (2016), not Source [1] (2019) as cited in the answer.
- **v2_current / q59** (fact): What is the penalty if I'm caught with unbooked luggage above the free allowance?  
  correct=1 faithful=0. The system answer incorrectly claims a minimum charge of Rs 50 for unbooked luggage, which is a rule for dogs found in the sources, not for luggage.
- **v2_current / q76** (conflict): Do senior citizens get a concession on rail fares?  
  correct=0 faithful=1. The system answer incorrectly states that senior citizens are currently entitled to concessions, whereas the reference answer clarifies that they are not included in the official 2025 concession rules, making the system's conclusion factually incorrect relative to the reference.
- **v2_current / q08** (fact): Can I cancel a counter (PRS) ticket at any railway station?  
  correct=1 faithful=0. The system answer claims that earlier rules required cancellations only at the issuing station, but this specific restriction is not mentioned in the provided sources.
- **v2_current / q26** (fact): Which trains are covered by the Refund Amendment Rules 2026 notified in January 2026?  
  correct=0 faithful=1. The system answer incorrectly states the rules apply only to Vande Bharat Sleeper Express, omitting Amrit Bharat II Express which is explicitly covered in the sources and reference answer.
- **v2_current / q34** (fact): Who signed the Gazette notification G.S.R. 41(E) (Refund Amendment Rules 2026)?  
  correct=0 faithful=1. The system answer identifies Praveen Kumar as the signer, whereas the reference answer states it was Shivendra Shukla; however, the system's claim is supported by Source [3] which shows Praveen Kumar's signature on the circular.
