# Private corroboration

You should be able to say “I was there” without handing over everywhere else you have been.

[Watch the two-minute demo](https://youtu.be/VStXKMa6BBQ) · [Download the video](docs/private-corroboration.mp4?raw=true) · [Captions](docs/private-corroboration.srt) · [Run the replay](#try-it-locally) · [Fog job records](docs/scale80-vm.md)

**What ran on Niobium Fog.** 80 simulated phones each encrypted their taps and what they were willing to share. A gigabyte of ciphertext went in. One number came out: **800 matching pairs, 42.5 seconds end to end** from the hackathon VM. All ten Fog runs matched the plaintext calculation after rounding.

**Who is protected, and from whom.** The people who tapped, from Fog and from whoever asks the question. Fog sees ciphertexts and submission metadata. The trustee decrypts one count. The asker gets a number, not a history of who went where.

**Who needs this.** Suppose I run a sovereign cloud. After an emergency repair, an auditor asks whether the person who did it was in an approved room in Europe. A corroborated beacon receipt, bound to the signed access request (proposed work), would give the auditor independent evidence about the room, and I wouldn't have to hand over anybody else's movements.

## The problem

I worked on authentication and authorization at Oracle Cloud. Location was the one problem I never cracked. If I'm going to let you do something because of where you are, how do I know you're there?

A physical beacon gives that claim something to refer to. Tap a beacon in a meeting room, at a conference, or on an object, and you keep a receipt you might later choose to show someone. In the design, each beacon has its own key and signs a fresh challenge from your phone. Now I know which beacon answered.

Fine. How do I know the beacon was in the room?

Everybody else who tapped it could help me answer that. But I don't want to own a database of everyone's movements. I want to sell stickers.

## The phones should not need a common map

Picture a conference. Alice taps at registration and at the coffee table. Billie taps at the coffee table and in the breakout room. Neither phone sees the whole connection. Alice and Billie never meet, and neither knows that someone will ask about that room a year from now.

They should not have to exchange location histories, learn about each other's private spaces, or stay online together. Each phone encrypts its taps and whether it's willing to help answer this question. Fog looks for two different submissions that connect registration to the room through the same intermediate beacon in the same time slot. Both have to have said yes. The phones can be offline. The trustee decrypts one number.

[![Two different sets of intermediate connections yield the same count. Open the video.](docs/private-corroboration.jpg)](https://youtu.be/VStXKMa6BBQ)

I can draw those connections because I made up the inputs. The number Fog releases doesn't contain them.

## What the experiment shows

| What changed in the test? | 8 phones | 80 phones |
|---|---:|---:|
| Times align and both sides permit the match | 8 | 800 |
| Shift the timing while keeping daily totals fixed | 0 | 0 |
| Restore timing and withhold permission on one side | 0 | 0 |
| Grant permission and swap the intermediate beacons | 8 | 800 |

Here's my favorite test. Swap which beacons connect the rooms and the answer is still 8, or 800. You can't tell those two cases apart from the answer.

Each row is a separate run. The count is matching pairs, so 800 pairs is not 800 people. Zero means not enough permitted evidence, and the answer alone won't tell you which zero you got.

**How long it took.** Eight phones ran in 16 to 23 seconds end to end from my laptop. Eighty phones took 206 seconds from my laptop and 42.5 seconds from the hackathon VM: same circuit, same gigabyte of input, fresh keys each time. Of the 42.5 seconds, 24.6 were evaluation including transfers. I don't have accelerator-only time.

| Recorded runs | Evidence |
|---|---|
| Four eight-phone cases | [Job IDs, timings and numerical errors](docs/indirect-results.md) |
| Four 80-phone cases from the Mac | [Results and plaintext agreement](docs/scale80.md) |
| Two 80-phone repeats from the VM | [Client comparison and job IDs](docs/scale80-vm.md) |

### Why use fully homomorphic encryption?

A phone can keep its own receipt. It can't see the connection, because the other half is on someone else's phone. Adding up daily totals doesn't work either: the first two rows have the same totals.

The [circuit](indirect/candidate.niob) applies permissions, matches observations across phones and adds up the matches, all on ciphertexts, using CKKS. Each submission is compared only with a running sum of the ones before it, so no submission can vouch for itself. More phones means more work; multiplication depth stays at three.

### Who trusts whom?

- **Witnesses** use one shared public key per run and a common encoding for beacons and time slots. They never exchange histories.
- **Fog** sees ciphertexts and submission metadata. It is trusted to run the agreed circuit. Encrypted permissions can't force it to.
- **One trustee** holds the secret key. Given an individual ciphertext, it could decrypt it.
- **An auditor** could weigh a signed request, a beacon receipt and independent corroboration.

**What this doesn't prove.** The NFC sticker in the video is a prop; the [challenge and signatures](production/beacon-demo.mjs) run in software, and the phones are simulated. The demo separates the roles, but on one trusted host. Binding a receipt to a real access request is proposed work. Repeated queries and outside information can still leak facts. And none of this tells you who held the phone, that someone was physically present, or that anyone was compliant.

The taps are synthetic. The arithmetic is not: Fog counted encounters it could not read, and the counts matched.

[Threat model and circuit details](indirect/design.md)

## From the experiment to a useful product

A beacon becomes more useful when people have a reason to rely on it. Their encounters could, with permission, improve the evidence behind the beacon. A better-supported beacon makes the next person's receipt worth more. A business could supply and maintain the beacons without becoming the custodian of where everyone went.

Different beacons need different expectations. A room marker should stay put. A book should travel. A conference sticker may only matter for a day. A useful trust model would judge each one against its intended role.

A meeting with a colleague, a visit to a friend and an afternoon at a conference belong to the same person's life. They don't belong to the same audience. Making one claim credible shouldn't require joining those parts of your life together. A production system would also have to keep contributions from becoming identifiers that link a person's movements across contexts. Encryption alone doesn't do that.

## Try it locally

From the repository root, serve the recorded eight-phone experiment with Python 3. No Fog account is needed for replay.

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory web
```

1. Open the [recorded experiment](http://127.0.0.1:8765/indirect/). Switch from **Aligned** to **Staggered** and watch the count change.
2. Compare **Alternate** and **Withheld**. Inspect the job ID and diagnostic data for each run.
3. Click **Check example locally**. A fictional issuer signed both a receipt and a report. The browser checks the signatures and matches their scope, so someone can show a receipt later without contacting the witnesses again.

### Verify or reproduce

```sh
python3 indirect/reference.py
python3 -m unittest discover -s tests -v
# Optional signature checks with Node.js 22+
node --test tests/*.test.mjs
node production/beacon-demo.mjs
```

For a fresh encrypted run, follow the [build and Fog instructions](indirect/README.md). The Docker route requires the Niobium SDK image (`ghcr.io/niobiuminc/fhe-dev:latest`) and a Fog login. See the [80-phone runner](indirect/scale80.md) for the larger fixture.

End-to-end times include fresh keys, independent encryption, transfers, evaluation and decryption.

The [earlier 16-phone experiment](docs/earlier-experiment.md) releases six aggregate counts; it is why I went on to keep the intermediate connections encrypted.

**Dan Vogel** · Seattle · December 10, 2026

Built with the [Niobium FHE Application Design skill](https://www.skills.sh/niobiuminc/niobium-skills/fhe-application-design).
