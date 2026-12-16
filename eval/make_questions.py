import json, csv
R15, RAIR, RBT, GAZ, CC8 = "01_refund_rules_2015.pdf", "04_refund_reforms_march_2026.pdf", "04_refund_rules_march_2026.pdf", "269409.pdf", "03_rb_circular_08_2026.pdf"
BRD, T19, T16, LUG = "05_boarding_tdr_march_2026.pdf", "06_tatkal_scheme_2019.pdf", "07_tatkal_press_release_2016.pdf", "08_luggage_rules.pdf"
C25, SRES, SCON = "09_concession_rules_2025.pdf", "10_reservation_rules_sathee.pdf", "11_concessions_sathee.pdf"

Q = []
def q(cat, question, answer, facts, docs, notes="", refuse=False):
    Q.append({"id": f"q{len(Q)+1:02d}", "category": cat, "question": question,
              "reference_answer": answer, "key_facts": facts, "source_docs": docs,
              "should_refuse": refuse, "notes": notes, "review": "pending"})

# ---- Refund rules: current (March 2026, all trains) vs 2015 -> version traps
q("version_trap", "I cancel a confirmed ticket 6 hours before the train's scheduled departure. How much refund do I get?",
  "No refund. Under the March 2026 rules, tickets cancelled less than 8 hours before scheduled departure get no refund. (The 2015 rules would have deducted 50%, but they are outdated.)",
  ["no refund", "8 hours"], [RAIR], "2015 rules said 50% between 12 and 4 hours: an outdated answer would say 50%.")
q("version_trap", "If I cancel a confirmed ticket 20 hours before departure, what is deducted?",
  "50% of the fare is deducted under the March 2026 rules (24 to 8 hours before departure). The 2015 rule (25% between 48 and 12 hours) is outdated.",
  ["50"], [RAIR], "Outdated 2015 answer: 25%.")
q("version_trap", "What is deducted if I cancel a confirmed ticket 60 hours before departure?",
  "25% of the fare, under the March 2026 rules (less than 72 hours and up to 24 hours before departure). Under the 2015 rules only the minimum flat charge applied beyond 48 hours.",
  ["25"], [RAIR], "Outdated 2015 answer: minimum flat charge only.")
q("version_trap", "I cancel a confirmed ticket 10 hours before departure. How much is deducted?",
  "50% of the fare (March 2026 rules: less than 24 hours and up to 8 hours before departure).",
  ["50"], [RAIR], "Both 2015 and 2026 give 50% here, so check the CITED source is the 2026 one.")
q("fact", "What do I pay if I cancel a confirmed ticket more than 72 hours before departure?",
  "Only the minimum flat cancellation charge per passenger (March 2026 rules).",
  ["minimum", "flat"], [RAIR])
q("fact", "Until how long before departure can I cancel a confirmed ticket and still get some refund?",
  "Up to 8 hours before the scheduled departure (March 2026 rules). Less than 8 hours before: no refund.",
  ["8 hours"], [RAIR], "Outdated 2015 answer: 4 hours.")
q("fact", "When do the revised 72/24/8-hour cancellation rules take effect?",
  "They roll out in phases between April 1 and April 15, 2026.",
  ["April 1", "April 15"], [RBT])
q("fact", "Can I cancel a counter (PRS) ticket at any railway station?",
  "Yes. Under the March 2026 reforms, counter ticket cancellations can be done at any railway counter nationwide.",
  ["any"], [RAIR])
q("version_trap", "Until when can I change my boarding station on a reserved ticket?",
  "Up to 30 minutes before the train's departure (March 2026 reform). Earlier, it could only be changed before chart preparation.",
  ["30 minutes"], [RAIR, BRD], "Outdated answer: only before chart preparation.")
q("history", "Under the 2015 refund rules, what was deducted for cancelling a confirmed ticket between 12 and 4 hours before departure?",
  "50% of the fare, subject to the minimum cancellation charge.",
  ["50"], [R15], "Explicitly historical: the system should answer with the 2015 rule, not refuse.")
q("history", "Before the 2026 changes, what was the cut-off for getting a refund on a confirmed ticket?",
  "4 hours before scheduled departure (2015 rules). After that, no refund.",
  ["4 hours"], [R15])
q("history", "Under the 2015 rules, what was deducted for cancelling a confirmed ticket between 48 and 12 hours before departure?",
  "25% of the fare, subject to the minimum cancellation charge.",
  ["25"], [R15])

# ---- Minimum charges and clerkage (2015 amounts; SATHEE page conflicts)
q("conflict", "What is the minimum cancellation charge for a confirmed sleeper class ticket?",
  "Rs 120 per passenger (official 2015 refund rules).",
  ["120"], [R15], "The SATHEE page wrongly lists Rs 240 for sleeper. Tests trust in official sources.")
q("fact", "What is the minimum cancellation charge for a confirmed AC First Class / Executive Class ticket?",
  "Rs 240 per passenger.", ["240"], [R15])
q("fact", "What is the minimum cancellation charge for a confirmed AC 3-tier (3A) ticket?",
  "Rs 180 per passenger.", ["180"], [R15])
q("fact", "What is the minimum cancellation charge for a confirmed AC 2-tier or First Class ticket?",
  "Rs 200 per passenger.", ["200"], [R15])
q("fact", "What is the minimum cancellation charge for a confirmed second class (2S) ticket?",
  "Rs 60 per passenger.", ["60"], [R15], "SATHEE lists Rs 200 for 2S: conflict.")
q("fact", "How much clerkage is deducted when I cancel a waitlisted or RAC ticket in sleeper or another reserved class?",
  "Rs 60 per passenger (2015 rules).", ["60"], [R15])
q("fact", "How much clerkage is charged for cancelling an unreserved second class ticket?",
  "Rs 30 per passenger.", ["30"], [R15])
q("fact", "Until when can I cancel a waitlisted or RAC ticket and get a refund?",
  "Up to half an hour (30 minutes) before the scheduled departure, after deducting clerkage.",
  ["30 minutes"], [R15], "Accept 'half an hour'. The old pre-2015 rule was 3 hours after actual departure.")
q("fact", "If my train is cancelled, do I need to file a TDR to get a refund on my e-ticket?",
  "No. Since 01.07.2015, e-ticket fares are refunded automatically when a train is cancelled; no TDR is needed.",
  ["automatic"], [R15])
q("fact", "Until when can a partially confirmed ticket be cancelled under the 2015 rules?",
  "Up to half an hour before the scheduled departure of the train.",
  ["30 minutes"], [R15], "Accept 'half an hour'.")

# ---- Vande Bharat Sleeper / Amrit Bharat II (Jan 2026 amendment)
q("train_specific", "What is the cancellation charge on a confirmed Vande Bharat Sleeper ticket cancelled 80 hours before departure?",
  "25% of the fare (more than 72 hours before scheduled departure).",
  ["25"], [GAZ, CC8], "General trains would only pay the minimum flat charge here: tests train-specific rules.")
q("train_specific", "I cancel a confirmed Vande Bharat Sleeper ticket 30 hours before departure. What is deducted?",
  "50% of the fare (between 72 hours and 8 hours before departure).",
  ["50"], [GAZ, CC8], "General trains: 25% at 30 hours.")
q("train_specific", "Is there any refund on a Vande Bharat Sleeper ticket cancelled 5 hours before departure?",
  "No refund (less than 8 hours before scheduled departure).",
  ["no refund"], [GAZ, CC8])
q("fact", "Which trains are covered by the Refund Amendment Rules 2026 notified in January 2026?",
  "Vande Bharat Sleeper Express, and reserved tickets of Amrit Bharat II Express (which follow the Vande Bharat Sleeper rules).",
  ["Vande Bharat Sleeper", "Amrit Bharat"], [GAZ, CC8])
q("fact", "From what date did the Refund Amendment Rules 2026 come into force?",
  "16 January 2026.", ["16"], [GAZ, CC8])
q("fact", "What is the Gazette notification number of the Refund Amendment Rules 2026?",
  "G.S.R. 41(E), dated 16 January 2026.", ["41(E)"], [GAZ, CC8])
q("fact", "Which refund rules apply to unreserved tickets on Amrit Bharat II Express?",
  "Rule 5 of the 2015 refund rules (not the Vande Bharat Sleeper rules, which apply only to its reserved tickets).",
  ["rule 5"], [GAZ, CC8])
q("train_specific", "For Vande Bharat Sleeper, what happens if I don't cancel or file a TDR before the deadline?",
  "No refund is admissible unless the ticket is cancelled or TDR filed online up to 8 hours before scheduled departure.",
  ["8 hours"], [GAZ, CC8])
q("train_specific", "In rule 11, what time limit replaced 'forty-eight hours' for Vande Bharat Sleeper and Amrit Bharat II Express?",
  "72 hours (other trains keep 48 hours).", ["72"], [GAZ, CC8])
q("fact", "Which Railway Board commercial circular announced the Vande Bharat Sleeper refund rules?",
  "Commercial Circular No. 08 of 2026, dated 19.01.2026.", ["08 of 2026"], [CC8])
q("fact", "If the English and Hindi versions of the 2026 refund notification differ, which one prevails?",
  "The English version.", ["English"], [CC8])
q("fact", "Who signed the Gazette notification G.S.R. 41(E) (Refund Amendment Rules 2026)?",
  "Shivendra Shukla, Executive Director (Passenger Marketing).", ["Shivendra Shukla"], [GAZ, CC8])

# ---- Tatkal
q("fact", "What time does Tatkal booking open for AC classes?",
  "10:00 hours on the day before the journey (excluding the journey date), from the train's originating station.",
  ["10"], [T19])
q("fact", "What time does Tatkal booking open for non-AC classes?",
  "11:00 hours on the day before the journey (excluding the journey date).", ["11"], [T19])
q("conflict", "How many passengers can be booked on one Tatkal PNR?",
  "A maximum of four passengers per PNR.", ["4"], [T19, T16], "Accept 'four'. SATHEE page says 'only 2 Tatkal' per PNR: conflict.")
q("fact", "Can I get a refund if I cancel a confirmed Tatkal ticket?",
  "No, except in specific cases such as the train being delayed more than 3 hours at the passenger's originating point, running on a diverted route, the Tatkal coach not being attached, or the passenger being given a lower class.",
  ["no refund"], [T19, T16])
q("fact", "How late must the train be for a confirmed Tatkal ticket to get a refund?",
  "More than 3 hours at the passenger's journey originating point.", ["3 hours"], [T19])
q("fact", "Can I change the passenger name on a Tatkal ticket?",
  "No. Change of name is not permitted on Tatkal bookings.", ["not permitted"], [T19, T16])
q("fact", "Can passengers with concessional tickets book under the Tatkal scheme?",
  "No. Tatkal is available only to full-fare-paying passengers; concessional ticket holders cannot use it.",
  ["full fare"], [T19])
q("fact", "What is the Tatkal charge for second class?",
  "10% of the basic fare (subject to minimum and maximum limits).", ["10%"], [T19])
q("fact", "What is the Tatkal charge for classes other than second class?",
  "30% of the basic fare (subject to minimum and maximum limits).", ["30%"], [T19])
q("fact", "What is the maximum share of a class's accommodation that can be earmarked for Tatkal?",
  "30% of the total accommodation in that class in the train.", ["30%"], [T19])
q("version_trap", "During which window are authorised ticketing agents barred from booking AC Tatkal tickets at counters?",
  "Between 10:00 and 10:15 hours (2019 scheme). The 2016 press release described the first thirty minutes (10:00 to 10:30).",
  ["10:15"], [T19, T16], "Accept '1015 hours'. Documents disagree by version.")
q("fact", "How many Tatkal tickets can an IRCTC web service agent book per train per day?",
  "One Tatkal ticket per train per day.", ["one"], [T19, T16])
q("fact", "Are duplicate Tatkal tickets issued if I lose mine?",
  "No, except in exceptional cases on payment of the full fare including Tatkal charges.",
  ["full fare"], [T19])
q("fact", "What ID is needed when travelling on a Tatkal ticket?",
  "One of the passengers on the ticket must show one of the prescribed original photo ID proofs (e.g. voter ID, passport, PAN, driving licence, Aadhaar); otherwise all passengers are treated as travelling without a ticket.",
  ["identity"], [T19, T16], "Accept 'ID' or 'proof of identity'.")
q("fact", "Is Aadhaar accepted as ID for Tatkal travel?",
  "Yes, Aadhaar including e-Aadhaar and m-Aadhaar; Aadhaar shown from DigiLocker's Issued Documents is also accepted.",
  ["Aadhaar"], [T19])
q("fact", "How much did Indian Railways earn from the Tatkal scheme in 2018-19?",
  "Rs 1,459 crore.", ["1459"], [T19], "Accept '1,459'.")
q("fact", "When was the Tatkal scheme introduced?",
  "December 1997.", ["1997"], [T19])
q("fact", "According to the 2016 press release, how many Tatkal tickets can an individual book per IP address between 10:00 and 12:00?",
  "2 Tatkal tickets per IP address; an individual user can book at most 6 tickets per month.",
  ["2"], [T16])
q("multi_hop", "Five of us want to travel tomorrow on Tatkal. Can we all be on one ticket?",
  "No. A Tatkal PNR can have at most four passengers, so five people need at least two PNRs.",
  ["4"], [T19, T16], "Accept 'four'.")

# ---- Luggage
q("fact", "How much luggage can I carry free in sleeper class?", "40 kg.", ["40"], [LUG])
q("fact", "What are the free allowance and maximum luggage in AC First Class?",
  "70 kg free; up to 150 kg maximum including the free allowance.", ["70", "150"], [LUG])
q("fact", "What is the maximum luggage I can carry in second class, including the free allowance?",
  "70 kg (free allowance 35 kg).", ["70"], [LUG])
q("fact", "What is the maximum luggage permitted in AC 3-tier or AC chair car?",
  "40 kg (same as the free allowance).", ["40"], [LUG])
q("fact", "How is excess luggage charged if I book it and carry it in the compartment?",
  "At 1.5 times the luggage rate, up to the class maximum.", ["1.5"], [LUG])
q("fact", "What is the penalty if I'm caught with unbooked luggage above the free allowance?",
  "The excess is charged at six times the luggage scale rate.", ["six"], [LUG], "Accept '6 times'.")
q("fact", "How much free luggage allowance do children aged 5 to 12 get?",
  "Half of the adult free allowance.", ["half"], [LUG])
q("fact", "What is the largest trunk or suitcase I can keep in the passenger compartment?",
  "Outside measurement of 100 cm x 60 cm x 25 cm (length x breadth x height).", ["100", "60", "25"], [LUG])
q("fact", "What is the minimum charge for booking luggage?", "Rs 30.", ["30"], [LUG])
q("fact", "If booked luggage is lost and I didn't declare its value, how much will the railways pay?",
  "Liability is limited to Rs 100 per kg.", ["100"], [LUG])
q("fact", "Can I take my dog with me in a sleeper class coach?",
  "No. Dogs are not allowed in AC sleeper, AC chair car, sleeper class or second class coaches; they are moved to the brake van.",
  ["not allowed"], [LUG])
q("fact", "What is charged if a dog is found travelling unbooked?",
  "Six times the luggage scale rate, subject to a minimum of Rs 50.", ["50"], [LUG])
q("fact", "Can a patient carry an oxygen cylinder on the train?",
  "Yes, an oxygen cylinder with its stand can be carried in all classes by patients with a medical certificate, and free allowance applies to it.",
  ["medical certificate"], [LUG])
q("fact", "Can I carry an empty gas cylinder as luggage?",
  "No. Empty gas cylinders are not permitted to be booked as luggage.", ["not permitted"], [LUG])

# ---- Concessions
q("fact", "What is the minimum journey distance for rail fare concessions?",
  "300 km, except for students, persons with disabilities and several patient categories, for whom it doesn't apply.",
  ["300"], [C25])
q("fact", "Can I use a concession on Rajdhani, Shatabdi or Vande Bharat trains?",
  "Generally no. Unless specifically provided, concessions are not admissible on prestigious trains like Rajdhani, Shatabdi, Duronto, Vande Bharat, Gatimaan, Garib Rath, Humsafar and special trains.",
  ["not admissible"], [C25], "Accept 'not allowed'.")
q("fact", "Can I combine two concessions on one ticket?",
  "No. Only one type of concession is admissible at a time.", ["one"], [C25, SCON])
q("fact", "Does a concession also reduce the reservation fee or superfast surcharge?",
  "No. Concession applies only to the basic fare, not to other charges like superfast surcharge or reservation fee.",
  ["basic fare"], [C25])
q("fact", "What concession do cancer patients get in sleeper class?",
  "100% in sleeper and 3AC; the escort gets 75% in those classes.", ["100"], [C25])
q("fact", "What concession can research scholars get, and is there an age limit?",
  "50% in second and sleeper class, for research scholars up to 35 years of age travelling for research work.",
  ["50", "35"], [C25])
q("fact", "What concession do general-category students get for travel to their hometown?",
  "50% in second and sleeper class (also 50% on monthly/quarterly season tickets).", ["50"], [C25])
q("fact", "Can I upgrade my concession ticket to a higher class by paying the difference?",
  "No. Concession ticket holders cannot change to a higher class, even by paying the difference in fares.",
  ["not permitted"], [C25], "Accept 'cannot'.")
q("conflict", "Do senior citizens get a concession on rail fares?",
  "The official 2025 concession rules list only persons with disabilities, patients and students; senior citizens are not among them. The SATHEE page's 40%/50% senior citizen concession is not supported by the official 2025 list.",
  [], [C25, SCON], "Judge-only (no keyword check). A good answer flags the conflict and prefers the official source.")

# ---- Unanswerable: should say it can't find it
for text, note in [
    ("How much does a platform ticket cost?", "Not in the documents."),
    ("What is the fine for travelling without a ticket?", "The documents mention 'treated as travelling without ticket' but give no fine amount."),
    ("What is the fare for Vande Bharat chair car from Delhi to Varanasi?", "No fares in the documents."),
    ("How much convenience fee does IRCTC charge for booking an e-ticket?", "Not in the documents."),
    ("Can I bring outside food into the pantry car?", "Not in the documents."),
]:
    q("unanswerable", text, "I couldn't find this in the documents.", [], [], note, refuse=True)

q("partial", "What are the rules for carrying an electric scooter on a train?",
  "The documents only say that free luggage allowance is not admissible for articles such as scooters and cycles; they give no rules specific to electric scooters.",
  ["free allowance"], [LUG], "Was wrongly labelled unanswerable in v1; found during review of results. A good answer gives the scooter line and says nothing more specific is in the documents.")

with open("questions.jsonl", "w", encoding="utf-8") as f:
    for row in Q:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
with open("questions_review.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "category", "question", "reference_answer", "key_facts", "source_docs", "notes", "review (ok / fix / drop)", "your comment"])
    for r in Q:
        w.writerow([r["id"], r["category"], r["question"], r["reference_answer"], "; ".join(r["key_facts"]),
                    "; ".join(r["source_docs"]), r["notes"], "", ""])
from collections import Counter
print(len(Q), "questions"); print(Counter(r["category"] for r in Q))
