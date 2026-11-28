# explore-1159: winner e2 compare-before-discount

HappyRobot branch `miguel/explore-1159-e2-compare-before-discount` (id 01a221d3-b7c6-704a-a175-032c9f6a89dd), forked from the head of development-branch, committed, never merged: ready for a seeded lane.

- change (prompt section): sections changed: Step 4 · Price objections (go only as far as needed, in this order)
- decision: race 10236 -> 12684 EUR per rep (+2448, 2.4 x noise), check 5571 -> 6432, no new penalty, bad sale or double order
- exam: an older build of the explorer also ran live v2 and e2 on the 40 X- buyers (12:13, before the team asked to keep
  them out): 5326 -> 4428 EUR per rep (-898, noise 1507, i.e. within 0.6 x noise). Recorded for transparency only; it was
  not used to pick e2 (e2 was screened in before it ran) and must not be used to pick anything.
- full agent: iterations/explore-1159/e2/

What e2 changes, in plain words: before offering any discount, Pablo first asks for the buyer's monthly number and
compares; a quote that already fits is never discounted; if it does not fit, he first looks for a cheaper
combination that still covers every stated need; only then the setup waiver and the 5/10/15 % ladder.
