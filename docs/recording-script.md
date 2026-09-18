# Recording Script for Piper Voice Training

The prompts to read. **373 hand-authored training sentences** covering every
English phoneme, cluster, sentence type, and number/acronym pattern, plus a
**60-sentence held-out test set** you must never train on, plus a script to top
up to ~1,300 utterances from a public-domain corpus.

Companion to [`piper-voice-cloning-guide.md`](./piper-voice-cloning-guide.md).
Read §3 of that guide (recording protocol) before your first session.

---

## Contents

| Block | Purpose | Count | Train on it? |
|---|---|---|---|
| [W](#block-w--warm-up) | Warm-up | 10 | ❌ Discard |
| [A](#block-a--vowels-and-diphthongs) | Vowels and diphthongs | 63 | ✅ |
| [B](#block-b--consonants-and-clusters) | Consonants and clusters | 60 | ✅ |
| [C](#block-c--prosody-and-sentence-types) | Prosody, questions, emphasis | 60 | ✅ |
| [D](#block-d--numbers-dates-times-money-units) | Numbers, dates, money, units | 50 | ✅ |
| [E](#block-e--abbreviations-acronyms-symbols) | Abbreviations, acronyms | 35 | ✅ |
| [F](#block-f--names-places-domain-terms) | Names, places, domain terms | 35 | ✅ |
| [G](#block-g--long-form-narrative) | Long sentences (8–14 s) | 40 | ✅ |
| [H](#block-h--short-fragments) | Short fragments | 30 | ✅ |
| [T](#block-t--held-out-test-set) | **Held-out test set** | 60 | ❌ **Never** |
| [Top-up](#topping-up-to-1300-utterances) | Public-domain corpus | ~930 | ✅ |

**Training total: ~1,300 utterances ≈ 2 hours.** Hand-authored blocks alone
(373) give you ~35 minutes — a usable voice, and the right place to stop if you
want to hear results before committing to the full 11–15 hours of recording.

---

## How to use this file

**Everything is already written the way you should say it.** Numbers are spelled
out (`twenty twenty-six`, not `2026`), acronyms that are spelled aloud are spaced
(`A P I`), and ones said as words are not (`NASA`). This is deliberate — the
transcript in `metadata.csv` must match the words you actually speak, or the
model learns a wrong phoneme mapping. Read exactly what is written.

**Suggested session plan** — 45–60 minutes each, roughly 100 prompts per session:

| Session | Blocks | Prompts | Why this order |
|---|---|---|---|
| 1 | W + A | 63 | Vowels first — easiest, gets you into rhythm |
| 2 | B | 60 | Clusters are tiring; do them fresh |
| 3 | C | 60 | Prosody needs energy |
| 4 | D + E | 85 | Tedious but mechanical |
| 5 | F + H | 65 | Names need care; fragments are quick |
| 6 | G | 40 | Long sentences — fewest prompts, most minutes |
| 7 | **T** | 60 | **Held-out set. Save to `heldout/`, not `wav/`.** |
| 8–12 | Top-up | ~930 | Grind sessions; 180–200 each |

Start every session with the Block W warm-up (discard it), then re-read the last
three prompts of the previous session and compare by ear before continuing.

> **Retake immediately** on any stumble, cough, chair creak, or deviation from
> the written text. Retakes cost seconds. Bad data costs you the model.

---

## Block W — Warm-up

**Discard these.** They exist to get your voice moving and to check levels.

```
W1.  The quick brown fox jumps over the lazy dog.
W2.  Red leather, yellow leather. Red leather, yellow leather.
W3.  Unique New York. Unique New York.
W4.  She sells seashells by the seashore.
W5.  Peter Piper picked a peck of pickled peppers.
W6.  How much wood would a woodchuck chuck if a woodchuck could chuck wood?
W7.  Around the rugged rocks the ragged rascal ran.
W8.  A proper cup of coffee from a proper copper coffee pot.
W9.  Testing, one, two, three. Testing, one, two, three.
W10. Good morning. This is a test recording, and my levels should be peaking
     between minus twelve and minus six decibels.
```

Check on W10: peaks in the −12 to −6 dBFS range, no clipping, no background hum.
Fix it now, not after 60 prompts.

---

## Block A — Vowels and diphthongs

Four sentences per vowel, so no vowel is under-represented.

```
A1.  We agreed to meet the team at three.
A2.  She keeps the receipts in a neat green sleeve.
A3.  Please believe me, the reason is perfectly simple.
A4.  The eager priest read each easy piece.
A5.  Bring six thin sticks in a big tin bin.
A6.  His little sister still lives in the city.
A7.  The kitten is sitting in the middle of it.
A8.  Quick, fix the ticket before it slips.
A9.  Ten men went to bed at ten.
A10. Send the best guest a fresh red pen.
A11. The weather in September was pleasant.
A12. Let me spell the name again carefully.
A13. The cat sat on the black mat and laughed.
A14. Pass the jam and half the ham to Sam.
A15. That man had a bad habit of clapping.
A16. Grab the map and the flat backpack.
A17. Father parked the car in the far yard.
A18. The calm guard marched past the barn.
A19. Ask for a large glass after the class.
A20. Her heart was hard to start.
A21. Tom dropped the hot pot on the rocks.
A22. The dog got lost in the thick fog.
A23. Stop the clock on top of the box.
A24. John washed a lot of soft cotton.
A25. Paul bought a tall door for the hall.
A26. The author called before the law was drawn.
A27. Walk north across the broad lawn.
A28. She saw all four horses at dawn.
A29. He took a good look at the wooden book.
A30. Put the full bag at the foot of the bed.
A31. The cook could not pull the hood shut.
A32. Two blue balloons flew through the room.
A33. The school pool is too cool to use.
A34. Choose a smooth spoon and a new tube.
A35. Whose group moved the furniture?
A36. The young couple loved the sunny summer.
A37. Just once, run up and touch the front.
A38. My brother cut the rough bundle.
A39. Enough trouble comes from other countries.
A40. The nurse turned and searched the third shirt.
A41. Her early work was worth the effort.
A42. The bird heard the girl's first word.
A43. A banana and a camera are on the sofa.
A44. The problem with the government is enormous.
A45. Another photograph of the family arrived.
A46. They came late to the train station today.
A47. Wait, the rain made the paint fade away.
A48. Take the eighth plate and place it straight.
A49. I might buy five white kites tonight.
A50. My wife likes the bright light outside.
A51. Try to find the right time to decide.
A52. The boy enjoyed the noisy toy.
A53. Roy avoided the oily coin.
A54. Please join us and point out your choice.
A55. Joe rode slowly home over the old road.
A56. Don't throw stones at the broken window.
A57. Most of the yellow boats float below.
A58. How now, brown cow, out of the house.
A59. The loud crowd found the south tower.
A60. Round about now the clouds came down.
A61. We're here to hear the cheerful pioneer.
A62. The careful bear shared a pair of chairs.
A63. The tourist was sure about the poor detour.
```

---

## Block B — Consonants and clusters

B30–B60 are the hard ones. They are also the ones that decide whether your voice
can say difficult words cleanly. Slow down; don't over-enunciate.

```
B1.  Bob put a big bag of pebbles by the pipe.
B2.  The public prepared a proper backup plan.
B3.  Ted admitted that the data did not add up.
B4.  The little bottle rattled on the metal table.
B5.  Greg kept the garden gate locked with a key.
B6.  The clock struck, and the cargo crate cracked.
B7.  Five brave wives left for the festival.
B8.  Of course the officer favoured the visitor.
B9.  Thirty-three thieves thought they thrilled the throne.
B10. This, that, these, and those are the other things.
B11. The author's third theory is worth another thought.
B12. Both brothers breathe through their mouths.
B13. Susan's scissors sliced the roses easily.
B14. Those zebras seized the cheese in the museum.
B15. She shared the fresh fish she showed the chef.
B16. The measure of his pleasure was unusual.
B17. A casual decision on the television version.
B18. Which chef chose the cheap chocolate chips?
B19. Jane just judged the huge orange bridge.
B20. He had a habit of holding his hat behind him.
B21. Many men mentioned the morning meeting.
B22. The long singing rang among the strong wings.
B23. Nine nurses knew nothing about the announcement.
B24. Lily will pull the little yellow ball.
B25. All the tall walls fell in full daylight.
B26. Rare red berries grew around the river.
B27. The writer arranged a regular arrival.
B28. We were well aware of what you wanted.
B29. Yesterday, the young yellow yacht yielded.
B30. Strong strangers struggled through the street.
B31. Splendid splashes sprayed across the spring.
B32. Three throws threatened to shatter the shrine.
B33. The scribe screwed the screen to the scratched frame.
B34. Twelve twins twisted the twine twice.
B35. Squirrels squeezed squarely into the square.
B36. Blue blossoms bloomed beside the black bridge.
B37. Clever clerks claimed the closed cloakroom.
B38. Flat flames flickered on the floor of the flat.
B39. Glad glances glittered through the glass.
B40. Plain plans played out on the plateau.
B41. Proud printers proved the problem was private.
B42. Trained travellers trusted the troubled train.
B43. Dreadful drizzle drained down the drive.
B44. Grey grass grew grudgingly in the ground.
B45. Frank's friend fried fresh fritters on Friday.
B46. Sweet swans swam swiftly through the swamp.
B47. Small smart smiths smashed the smoky smell.
B48. Snow snapped the snug snowman's nose.
B49. Quiet queens quickly questioned the quota.
B50. Shrewd shrimp shrank in the shrinking shroud.
B51. He glimpsed the sixths and twelfths in the texts.
B52. The strengths of the lengths were tested.
B53. She acts, adapts, and accepts the facts.
B54. The world's worst thirsts burst all at once.
B55. He asked, risked, and whisked past the desks.
B56. The months' costs exceeded the hosts' budgets.
B57. Twelfth night's guests left their gifts.
B58. The prompts, attempts, and exemptions were counted.
B59. He filmed, calmed, and helped among the elms.
B60. Wolves' halves and knives' edges were sharpened.
```

---

## Block C — Prosody and sentence types

Read these for **meaning**, not for the phonemes. Let the question marks actually
rise and the exclamations actually land — flat delivery here produces a flat
voice forever.

```
C1.  Are you coming with us tomorrow?
C2.  Did she finish the report already?
C3.  Is that really what he said?
C4.  Would you like some tea?
C5.  Can we talk about this later?
C6.  Have you ever been to Kerala?
C7.  What time does the train leave?
C8.  Where did you put the keys?
C9.  Why would anyone do that?
C10. Who is responsible for this decision?
C11. How many people are attending?
C12. Which one do you prefer?
C13. You're not serious, are you?
C14. It's rather cold today, isn't it?
C15. She already knows, doesn't she?
C16. That's absolutely brilliant!
C17. Watch out!
C18. Oh no, I completely forgot!
C19. What a wonderful surprise!
C20. Stop right there!
C21. Please close the door behind you.
C22. Turn left at the second traffic light.
C23. Don't forget to bring your passport.
C24. Read the instructions carefully before you begin.
C25. We need milk, bread, eggs, butter, and a bag of rice.
C26. The report covers design, development, testing, and deployment.
C27. He speaks English, Hindi, Tamil, and a little French.
C28. First, we gather the data; second, we clean it; third, we analyse it.
C29. The manager, who had only just arrived, asked for a summary.
C30. My laptop, which is barely two years old, has stopped charging.
C31. The results, surprisingly, were better than expected.
C32. He said, and I quote, that it would never happen.
C33. I never said she took the money.
C34. I didn't say that; I said something completely different.
C35. It's not what you said, it's how you said it.
C36. She wanted the blue one, not the green one.
C37. "I'll be there by six," she said, "if the traffic allows."
C38. He asked, "Are you absolutely certain about this?"
C39. "No," I replied. "Not under any circumstances."
C40. If the server goes down again, we will need a backup plan.
C41. Although it was raining heavily, the match continued.
C42. Because the deadline moved, everything else had to shift.
C43. Unless something changes, we should expect the same result.
C44. When the committee finally reconvened after the long adjournment, it became
     clear that nobody had read the revised proposal, and the discussion had to
     begin again from the beginning.
C45. The engineer explained that while the prototype worked reliably in the
     laboratory, conditions in the field were considerably harsher, and further
     testing would be required before any deployment.
C46. Despite the fact that the forecast had predicted clear skies for the entire
     weekend, we packed umbrellas, raincoats, and a spare change of clothes,
     which turned out to be an extremely sensible decision.
C47. She had always believed that the best way to learn something difficult was
     to teach it to someone else, and after twenty years of practice she had
     found no reason to change her mind.
C48. Well, I suppose that depends on what you mean.
C49. Actually, now that you mention it, I do remember.
C50. So, anyway, where were we?
C51. The meeting starts at nine.
C52. It rained for most of the afternoon.
C53. The library closes early on Sundays.
C54. There is a small café on the corner of the street.
C55. The new policy takes effect at the beginning of next quarter.
C56. Most of the participants agreed with the proposed changes.
C57. Traffic on the highway was moving slowly in both directions.
C58. The document has been updated to reflect the latest figures.
C59. He spent the entire morning reorganising the storage room.
C60. Nothing else of consequence happened that day.
```

---

## Block D — Numbers, dates, times, money, units

Already written in spoken form. **Read exactly as written** — if you say "two
thousand twenty-six" where it says "twenty twenty-six", fix the transcript
afterwards or retake.

```
D1.  The meeting is at nine fifteen in the morning.
D2.  Call me back at four thirty this afternoon.
D3.  The train departs at seven forty-five and arrives at eleven oh five.
D4.  It is exactly twelve noon.
D5.  We closed the deal at two minutes past midnight.
D6.  Today is the third of March, twenty twenty-six.
D7.  She was born on the twenty-second of September, nineteen eighty-eight.
D8.  The contract runs from January first to December thirty-first.
D9.  The building was completed in nineteen seventy-four.
D10. We expect results sometime in the second quarter of twenty twenty-seven.
D11. One, two, three, four, five, six, seven, eight, nine, ten.
D12. Eleven, twelve, thirteen, fourteen, fifteen, sixteen, seventeen, eighteen,
     nineteen, twenty.
D13. Thirty, forty, fifty, sixty, seventy, eighty, ninety, one hundred.
D14. First, second, third, fourth, fifth, sixth, seventh, eighth, ninth, tenth.
D15. The population reached one million two hundred thousand.
D16. He counted three hundred and forty-seven items.
D17. That is roughly two point five times the original estimate.
D18. The temperature dropped to minus twelve degrees.
D19. Add zero point seven five to the total.
D20. Approximately sixty-eight percent of respondents agreed.
D21. The discount is fifteen percent off the listed price.
D22. It costs four dollars and fifty cents.
D23. The invoice came to one thousand two hundred and thirty rupees.
D24. She paid ninety-nine pounds for the ticket.
D25. The budget increased from two million to three point two million euros.
D26. My phone number is nine eight seven six five, four three two one zero.
D27. Dial five five five, zero one nine eight.
D28. The reference code is A B seven four, dash two nine.
D29. The flight number is I X two six three.
D30. Room number four hundred and twelve, fourth floor.
D31. The file is two hundred and fifty-six megabytes.
D32. Download speeds reached one hundred megabits per second.
D33. The drive holds two terabytes.
D34. It weighs about seventy-five kilograms.
D35. The distance is twelve point four kilometres.
D36. She ran five miles in forty-two minutes.
D37. The room is three metres by four and a half metres.
D38. Add two hundred millilitres of water.
D39. The engine runs at three thousand revolutions per minute.
D40. Bake it at one hundred and eighty degrees Celsius for twenty-five minutes.
D41. Chapter seven, page one hundred and forty-three.
D42. Version two point one point four was released last week.
D43. Section three, subsection b, paragraph two.
D44. The score was three to one at half time.
D45. It happened on the twenty-fifth, not the twenty-sixth.
D46. Between nineteen ninety-five and two thousand and five, everything changed.
D47. One half, one third, two thirds, three quarters.
D48. The odds are about one in ten thousand.
D49. Please hold for two to three minutes.
D50. Nineteen out of twenty tests passed successfully.
```

---

## Block E — Abbreviations, acronyms, symbols

Spaced capitals (`A P I`) mean **spell it out letter by letter**. Unspaced
(`NASA`) means **say it as a word**.

```
E1.  Doctor Raghavan will see you now.
E2.  Mister and Missus Patel arrived early.
E3.  Professor Anand teaches on Tuesdays.
E4.  Saint Thomas Road is closed for repairs.
E5.  The package is from Amazon dot com.
E6.  Visit our website at example dot co dot in.
E7.  Send it to support at example dot com.
E8.  NASA confirmed the launch window.
E9.  The NATO summit begins on Monday.
E10. She works for UNESCO in Paris.
E11. The B B C reported the story first.
E12. He has a P H D in computational linguistics.
E13. The C E O and the C F O disagreed.
E14. Check the U R L before you click.
E15. My I P address changed overnight.
E16. The A P I returned a four oh four error.
E17. Save it as a P D F, not a J P E G.
E18. The G P U has sixteen gigabytes of memory.
E19. Turn on the air conditioning, or the A C, as we call it.
E20. I'll text you the O T P.
E21. The G S T rate changed in April.
E22. Please submit the K Y C documents.
E23. He passed the I A S examination.
E24. The I S O standard requires annual review.
E25. Use H T T P S, never plain H T T P.
E26. For example, consider the following case.
E27. That is to say, we have no alternative.
E28. Et cetera, et cetera, and so forth.
E29. See figure three, versus figure four.
E30. Approximately one hundred, plus or minus five.
E31. The ratio is three to one.
E32. Press control, alt, delete.
E33. The hashtag was trending all evening.
E34. Billed at the rate of ten per hour.
E35. Copyright twenty twenty-six, all rights reserved.
```

---

## Block F — Names, places, domain terms

Say names the way **you** naturally say them. Consistency with your own habits
matters more than any dictionary.

```
F1.  Rupak, Ananya, Vikram, Meera, and Karthik joined the call.
F2.  Please welcome Doctor Sarah Chen and Mister Olusegun Adeyemi.
F3.  The message was from Siobhan, Joaquín, and Krzysztof.
F4.  Missus Nguyen introduced Mister Bhattacharya to Miss O'Sullivan.
F5.  Bengaluru, Hyderabad, Chennai, Mumbai, and Kolkata.
F6.  The flight connects Delhi to Frankfurt via Dubai.
F7.  She moved from Thiruvananthapuram to Edinburgh last year.
F8.  Worcestershire, Gloucestershire, and Leicestershire.
F9.  The conference is in Reykjavik, and then Ljubljana.
F10. We drove from Albuquerque to Phoenix in a single day.
F11. The repository is hosted on GitHub.
F12. Install it with pip, then run the Python script.
F13. The Kubernetes cluster scaled automatically.
F14. PostgreSQL handles the transactional workload.
F15. We deployed the container to A W S last night.
F16. The model runs on ONNX Runtime.
F17. Check the logs in Grafana and Prometheus.
F18. The frontend uses React and TypeScript.
F19. Redis caches the session tokens.
F20. The neural network converged after fifty epochs.
F21. Adjust the learning rate and the batch size.
F22. The algorithm has logarithmic time complexity.
F23. We use a transformer architecture with attention.
F24. The inference latency is under fifty milliseconds.
F25. Quantisation reduced the model size considerably.
F26. The patient presented with acute bronchitis.
F27. Administer the anaesthetic before the procedure.
F28. The diagnosis required an M R I scan.
F29. Pharmaceutical manufacturing follows strict protocols.
F30. The parliamentary committee reconvened in February.
F31. Entrepreneurship requires perseverance and adaptability.
F32. The architect specialised in sustainable infrastructure.
F33. Photosynthesis converts light into chemical energy.
F34. The Mediterranean climate suits olive cultivation.
F35. Onomatopoeia, colloquialism, and juxtaposition.
```

> **Add 20–40 of your own domain terms here.** If you'll use this voice to read
> your own writing, your product names, client names, and jargon belong in the
> training data. This is the cheapest quality win available to you.

---

## Block G — Long-form narrative

These run 8–14 seconds each. **They matter disproportionately** — without them
the model falls apart on long sentences, which is the single most common
complaint about under-trained Piper voices. Breathe at the commas; don't rush.

```
G1.  The morning began quietly enough, with nothing more than a thin grey light
     through the curtains and the distant sound of traffic building on the main
     road, but by nine o'clock everything had changed completely.
G2.  She had spent the better part of three years working on the project, and
     although there had been moments when abandoning it seemed like the only
     sensible option, she was glad now that she had persisted.
G3.  There is a particular kind of silence that settles over a library in the
     late afternoon, when the light has gone soft and orange, and the only sound
     is the occasional turning of a page.
G4.  The instructions were clear enough on paper, but anyone who had actually
     tried to follow them knew that the second step was impossible without a
     tool the manufacturer no longer supplied.
G5.  What struck him most was not the size of the building, which was impressive
     enough, but the extraordinary care that had gone into details almost nobody
     would ever notice.
G6.  Every year the same argument surfaced at the annual meeting, and every year
     it was resolved in the same unsatisfactory way, with a promise to revisit
     the question at some unspecified later date.
G7.  If you had asked her ten years earlier whether she would ever live in a
     city like this one, she would have laughed, and yet here she was, unable to
     imagine living anywhere else.
G8.  The recipe had been passed down through four generations, written first in
     pencil and then copied over in ink, with small corrections added in the
     margins by whoever happened to be cooking.
G9.  Negotiations continued late into the evening, and although both sides
     claimed afterwards that progress had been made, nobody was willing to say
     precisely what had been agreed.
G10. He remembered the smell of the workshop more vividly than anything else:
     sawdust and machine oil and the faint metallic tang of a soldering iron
     that was always left switched on.
G11. The difficulty with predicting the weather in that part of the country is
     not a shortage of data, but the fact that conditions can change entirely
     within the space of a single hour.
G12. Once the initial excitement had faded, the team settled into the slower and
     considerably less glamorous work of documentation, testing, and the endless
     small fixes nobody outside the project would ever see.
G13. Reading the letter a second time, she noticed something she had missed
     before, a single sentence near the end that changed the meaning of
     everything that had come before it.
G14. The train travelled north through countryside that grew steadily emptier,
     past fields and fences and the occasional farmhouse, until eventually there
     was nothing outside the window but low hills and a great deal of sky.
G15. Although the technology had existed for more than a decade, it was only
     when the cost fell below a certain threshold that ordinary people began to
     find genuine uses for it.
G16. There were two schools of thought on the matter, and the disagreement
     between them had persisted so long that most participants had forgotten
     what the original question actually was.
G17. She always maintained that the hardest part of any long project was not the
     beginning, which was exciting, nor the end, which was satisfying, but the
     long uncertain middle.
G18. The museum's collection had been assembled almost entirely by accident,
     through a series of bequests and donations from people who had no
     particular interest in one another's fields.
G19. By the time the last of the guests had left it was nearly two in the
     morning, the kitchen was in a state of complete disaster, and nobody had
     the energy to do anything about it.
G20. What the report failed to mention, and what anyone familiar with the
     situation would have considered essential context, was that the same
     approach had already been tried twice before.
G21. He had a habit of arriving exactly four minutes early to every appointment,
     a practice he had adopted in his twenties and had never once, in the
     intervening thirty years, seen any reason to abandon.
G22. The island is reachable only by ferry, and only in the summer months, which
     explains both its remarkable state of preservation and the fierce loyalty
     of the few hundred people who live there.
G23. It is worth remembering that most of what we now consider obvious was, at
     some point, a genuinely controversial idea defended by a small minority
     against considerable opposition.
G24. The old bridge had been scheduled for demolition for so many years that the
     notice announcing its closure was greeted less with sadness than with a
     kind of weary disbelief.
G25. She explained the process twice, slowly and without any trace of
     impatience, and then handed over the paperwork and waited while he read
     every line of it.
G26. Looking back, the warning signs had all been there, but they had been
     scattered across enough different departments that nobody had ever seen
     them together in one place.
G27. The garden had been left untended for most of a decade, and what had once
     been carefully separated beds was now a single dense tangle of roses,
     nettles, and something with small yellow flowers nobody could identify.
G28. Two things became clear during the first week: the equipment was
     considerably older than the inventory suggested, and the only person who
     understood how it worked had retired in March.
G29. In principle the system was designed to handle a hundred simultaneous
     users; in practice it began to struggle somewhere around forty, and nobody
     could agree on why.
G30. Every language makes distinctions that seem entirely natural to its
     speakers and completely arbitrary to everyone else, which is one reason
     translation is so much harder than it looks.
G31. He set out at first light carrying nothing but a small pack, a map that
     turned out to be fifteen years out of date, and an optimism that lasted
     almost until lunchtime.
G32. The conversation moved, as these conversations always do, from the specific
     problem at hand to a much broader disagreement about priorities that had
     been simmering for months.
G33. What makes the recording remarkable is not its technical quality, which is
     poor even by the standards of the period, but the simple fact that it
     exists at all.
G34. Having spent a considerable amount of time and money on the renovation,
     they were reluctant to admit, even to each other, that the house had been
     more comfortable before.
G35. The committee's final recommendation ran to over two hundred pages, but the
     substance of it could be summarised in a single sentence that appeared,
     almost apologetically, on page one hundred and ninety-four.
G36. There was a long pause on the other end of the line, long enough that she
     checked the screen to see whether the call had disconnected, and then he
     said simply, "All right."
G37. Small towns along that stretch of coast share a particular architecture:
     low stone houses turned away from the sea, narrow streets that break the
     wind, and almost no windows facing north.
G38. The experiment was repeated eleven times with essentially identical
     results, which was reassuring, and then a twelfth time with a completely
     different outcome, which was not.
G39. Anyone can learn the rules in an afternoon, but it takes years to develop
     the judgement to know which of them can safely be broken, and when.
G40. By the following spring the whole affair had been more or less forgotten by
     everyone except the handful of people whose lives it had permanently
     rearranged.
```

---

## Block H — Short fragments

Very short inputs break weak TTS models — they clip the first phoneme, or trail
off into noise. These fix that. Record each with a clean natural intonation and
a clear stop.

```
H1.  Yes.
H2.  No.
H3.  Maybe.
H4.  Okay.
H5.  Thanks.
H6.  Sorry.
H7.  Hello.
H8.  Goodbye.
H9.  Please.
H10. Right.
H11. Exactly.
H12. Absolutely.
H13. Of course.
H14. Not quite.
H15. One moment.
H16. Hold on.
H17. Go ahead.
H18. Never mind.
H19. I see.
H20. Understood.
H21. Good morning.
H22. Good evening.
H23. Thank you very much.
H24. You're welcome.
H25. Excuse me.
H26. Well done.
H27. That's correct.
H28. Try again.
H29. Almost there.
H30. All set.
```

---

## Block T — Held-out test set

> ## ⚠️ DO NOT TRAIN ON THIS BLOCK
>
> Save these to `dataset/heldout/`, list them in `dataset/test.csv`, and keep
> them out of `dataset/metadata.csv`. The evaluation harness in §9 of the guide
> synthesises this text and compares it against these real recordings. If the
> model has seen them, **every quality number you compute is meaningless** — you
> will be measuring memorisation, not generalisation.

Record them in the same session conditions as everything else.

```
T1.  The committee approved the revised budget on Thursday.
T2.  Where did you say the conference was being held?
T3.  Please confirm your booking before the fifteenth of October.
T4.  That is genuinely the best news I have heard all week!
T5.  Nine, eighteen, twenty-seven, thirty-six, forty-five.
T6.  The invoice total came to seven thousand four hundred rupees.
T7.  Doctor Fernandes will review the results on Monday morning.
T8.  The A P I documentation has not been updated since March.
T9.  Bengaluru traffic was unusually light this morning.
T10. She asked whether the deadline could be extended by a week.
T11. Stop.
T12. Thank you for waiting.
T13. Although the proposal had obvious merit, the timing was wrong, and the
     committee decided unanimously to postpone any decision until the following
     quarter.
T14. Three brave thieves thought the throne was theirs.
T15. Put the full cookbook back on the wooden shelf.
T16. I might try the white kite tonight.
T17. How loud was the crowd outside the house?
T18. Joe rode home slowly over the old stone road.
T19. The measure of her pleasure was unusual.
T20. Twelve twins twisted the twine twice.
T21. The strengths of the twelfths were tested against the sixths.
T22. Is that what you actually meant to say?
T23. Why did nobody mention this earlier?
T24. It's rather warm in here, isn't it?
T25. Milk, bread, rice, lentils, and two kilograms of onions.
T26. The manager, who had arrived only minutes before, asked for clarification.
T27. I didn't say she stole it; I said she knew about it.
T28. "We'll decide tomorrow," he said, "once everyone has read the summary."
T29. If the power fails again, the backup generator should start automatically.
T30. The meeting was moved from two fifteen to four forty-five.
T31. Version three point two point one was released on the eighth of June.
T32. Roughly eighty-two percent of the samples passed inspection.
T33. My reference number is K L nine three, dash four seven.
T34. The file is one point eight gigabytes.
T35. Heat the oven to two hundred degrees Celsius.
T36. Professor Iyer published the paper in nineteen ninety-six.
T37. Send the documents to records at example dot org.
T38. The U N E S C O delegation arrives on Wednesday.
T39. Convert it to a P N G before uploading.
T40. Ananya, Karthik, Siobhan, and Joaquín confirmed their attendance.
T41. The flight from Hyderabad to Zurich was delayed by two hours.
T42. The PostgreSQL migration finished without any errors.
T43. Inference latency dropped below thirty milliseconds after quantisation.
T44. The patient was prescribed antibiotics for a respiratory infection.
T45. Parliamentary procedure requires a two-thirds majority.
T46. There is a particular quality to the light in late October that
     photographers spend entire careers trying to capture, and which almost
     never appears in the photographs themselves.
T47. Having read the contract three times, she still could not determine who was
     responsible for the maintenance costs.
T48. The old workshop smelled of sawdust, machine oil, and something faintly
     metallic that he could never quite place.
T49. Most of the participants agreed, though a small number remained unconvinced
     by the reasoning.
T50. Nothing particularly interesting happened for the rest of the afternoon.
T51. Understood.
T52. Not quite.
T53. One moment, please.
T54. Around the rugged rocks the ragged rascals ran.
T55. Six thick thistle sticks.
T56. She sees cheese, and the sixth sheikh's sheep sleeps.
T57. The nurse searched the third shirt for her purse.
T58. Paul thought the tall walls were drawn too broadly.
T59. We're here to hear the cheerful engineer.
T60. That concludes the held-out test set.
```

---

## Topping up to 1,300 utterances

The 373 hand-authored training prompts give you ~35 minutes — enough for a
recognisable voice. To reach the ~2-hour sweet spot, add ~930 prompts from
[**CMU Arctic**](http://festvox.org/cmu_arctic/), a public-domain,
phonetically-balanced prompt set of 1,132 sentences drawn from Project Gutenberg
texts. It is the standard corpus for exactly this purpose.

```python
# build_prompts.py — assemble the full prompt list
import re, urllib.request, pathlib

ARCTIC = "http://festvox.org/cmu_arctic/cmuarctic.data"
TARGET_TOTAL = 1300

# 1. hand-authored blocks, extracted from the fenced code blocks in this file
md = pathlib.Path("docs/recording-script.md").read_text(encoding="utf-8")
blocks = re.findall(r"```\n(.*?)\n```", md, re.S)

def parse(block, prefixes):
    out, cur = [], None
    for line in block.splitlines():
        m = re.match(r"([A-Z])(\d+)\.\s+(.*)", line)
        if m and m.group(1) in prefixes:
            if cur: out.append(cur)
            cur = m.group(3).strip()
        elif cur is not None and line.startswith("     "):
            cur += " " + line.strip()          # continuation line
    if cur: out.append(cur)
    return out

train, held = [], []
for b in blocks:
    train += parse(b, set("ABCDEFGH"))
    held  += parse(b, {"T"})
train = [t for t in train if t]                 # W block is excluded by prefix
print(f"hand-authored: {len(train)} train, {len(held)} held-out")

# 2. top up from CMU Arctic
raw = urllib.request.urlopen(ARCTIC).read().decode("utf-8", "replace")
arctic = [m.group(1).strip() for m in re.finditer(r'"(.*?)"', raw)]
arctic = [s for s in arctic if 25 <= len(s) <= 180 and not re.search(r"\d", s)]
print(f"CMU Arctic usable: {len(arctic)}")

need = max(0, TARGET_TOTAL - len(train))
train += arctic[:need]

pathlib.Path("prompts.txt").write_text("\n".join(train), encoding="utf-8")
pathlib.Path("prompts_heldout.txt").write_text("\n".join(held), encoding="utf-8")
print(f"wrote prompts.txt ({len(train)}) and prompts_heldout.txt ({len(held)})")
```

Digits are filtered out of the Arctic prompts because they'd be ambiguous to
read — Block D already covers numbers deliberately, in unambiguous spoken form.

**Other public-domain sources** if you want more or different material:

| Source | Size | Notes |
|---|---|---|
| [CMU Arctic](http://festvox.org/cmu_arctic/cmuarctic.data) | 1,132 | Phonetically balanced, the default choice |
| [Harvard/IEEE sentences](https://www.cs.columbia.edu/~hgs/audio/harvard.html) | 720 | Phonetically balanced, very short |
| [LJSpeech transcripts](https://keithito.com/LJ-Speech-Dataset/) | 13,100 | Huge; contains digits needing normalisation |
| Project Gutenberg | ∞ | Free-form; needs your own sentence splitting and filtering |

**Your own writing is better than any of them.** If the voice will read your
emails, blog posts, or documentation, sample a few hundred sentences from that
text. Matching your training distribution to your actual use is worth more than
any amount of generic phonetic balance.

---

## Checking phonetic coverage

Before you commit 11 hours to recording, confirm the prompt list actually covers
English. This phonemizes everything with espeak-ng and reports the rarest
phonemes.

```python
# coverage.py — phoneme histogram over the prompt list
import subprocess, collections, unicodedata, sys

prompts = [l.strip() for l in open("prompts.txt", encoding="utf-8") if l.strip()]
text = "\n".join(prompts)
ipa = subprocess.run(["espeak-ng", "-v", "en-us", "--ipa=3", "-q"],
                     input=text, capture_output=True, text=True,
                     encoding="utf-8").stdout

counts = collections.Counter(
    c for c in unicodedata.normalize("NFD", ipa)
    if c.isalpha() or c in "ɪʊəɜɑɒɔæʌθðʃʒŋɹɾʔˈˌ"
)
total = sum(counts.values())
print(f"{len(prompts)} prompts, {total:,} phoneme tokens, "
      f"{len(counts)} distinct symbols\n")

for ph, n in counts.most_common():
    bar = "█" * max(1, int(60 * n / counts.most_common(1)[0][1]))
    flag = "  ← RARE" if n < total * 0.001 else ""
    print(f"  {ph:3s} {n:7,d}  {bar}{flag}")

rare = [p for p, n in counts.items() if n < total * 0.001]
print(f"\n{len(rare)} phonemes under 0.1% of tokens: {' '.join(rare)}")
print("Add prompts containing these, or accept they'll be weak in the model.")
```

> Needs `espeak-ng` on PATH. Windows: `winget install eSpeak-NG` or grab the
> installer from the [espeak-ng releases](https://github.com/espeak-ng/espeak-ng/releases).

A healthy list has **no phoneme below ~0.1%** of tokens. The usual offenders in
English are /ʒ/ (*measure*, *vision*) and /ɔɪ/ (*boy*, *coin*) — Blocks A and B
target both deliberately, but if the checker still flags them after your top-up,
add a handful more sentences containing them.

---

## Progress tracker

Copy into a notes file and fill in as you go.

| Session | Date | Blocks | Prompts | Retakes | Minutes | Notes |
|---|---|---|---|---|---|---|
| 1 | | W + A | /63 | | | |
| 2 | | B | /60 | | | |
| 3 | | C | /60 | | | |
| 4 | | D + E | /85 | | | |
| 5 | | F + H | /65 | | | |
| 6 | | G | /40 | | | |
| 7 | | **T (held-out)** | /60 | | | **→ `heldout/`** |
| 8 | | Top-up 1 | /200 | | | |
| 9 | | Top-up 2 | /200 | | | |
| 10 | | Top-up 3 | /200 | | | |
| 11 | | Top-up 4 | /200 | | | |
| 12 | | Top-up 5 | /130 | | | |

Track **retakes per session**. A rising retake rate means you're tired — stop
and continue tomorrow. Data recorded while tired is data you'll wish you hadn't
kept.

When you're done, continue at
[§4 Preparing the dataset](./piper-voice-cloning-guide.md#4-preparing-the-dataset).
