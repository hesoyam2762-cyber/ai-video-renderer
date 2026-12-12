# Waymo: independent narration QA (locked Algenib)
  
**Verdict:** no evidence of an omitted clause or lost negation at 09:44.8–09:49.4. The alarming partial transcript is a clipped-input ASR artifact. Exact pronunciation in the unmatched single word “has”, and in several numerals, remains unverified. No source was modified or re-rendered.

## What was checked

- Recomputed the vision-independent identities: the 782.080 s, mono PCM16, 24 kHz voice SHA-256 is `d758477118ee4f67c2cb9c5c2fd22a119cadef5e3704c9a569a974d12a67ccc5`, exactly the voice hash in `words.json`. The latter’s script hash matches `sections.json`: `7add6694b27fcbdc4465ab023ebeddcaa687fc417fe1e1cc6a2f79c0a7d43d88`.
- Reviewed the full-track Faster Whisper small.en alignment (97.9567%, 2,496 expected tokens, 51 unaligned). The code uses unprompted recognition, then exact normalized token-to-token matching; a token with a timestamp has a literal recognized counterpart rather than a guessed time. This is machine evidence, not proof of pronunciation.
- Inspected the original short-window recognizer code and measured the waveform directly from raw samples with Python/NumPy. Exact zero runs of at least 0.21 s occur at 287.470–287.690 and 589.650–589.870, consistent with the join script’s deliberate 0.22 s pauses. These are between sentences.
- Read act source boundaries. Act 2 ends with the disputed sentence in full; Act 3 opens “Even that comes with a tradeoff.” The fresh-ASR attempt could not install Faster Whisper or fetch the model, with the package/CDN requests timing out. No fresh machine transcript or perceptual listening was obtained in this audit, and the final sound mix is outside its scope.
- Validated the approved source opener as untouched: its SHA-256 `ca6139be53da2f23630fbb959550406d291a0d9141002cb393b04759d0e5d083` matches the shipped checksum. Both streams are 25.300 s, and video has 759 frames. This does not verify how any future assembled export preserves it.

## Disputed line, exact timing

The prior clip audit starts two seconds before the join, i.e. **587.870 s**. It cuts out the first clause and starts after the negation. Its output (“What a claim about a feature Waymo was introduced”) cannot establish what was said before 587.870 s. Full-track recognition independently identified “that’s an example of a safer decision rule” at 584.800–587.360 and “not a claim about a feature Waymo … introduced” through 589.440. “Not” specifically aligns to 587.780–587.840, where unweighted PCM RMS is −12.3 dBFS (peak −2.5), not silence. There is also signal at 588.920–589.080 (−23.7 dBFS RMS, peak −9.7) where “has” could fit; waveform alone cannot distinguish “has” from another phoneme or timing spill. Only “has” lacks exact matching. The likely problem is a short-window ASR misread, not an actual change in factual meaning. Keep narration unchanged; if a perceptual check is possible, listen to 583.9–591.0 in context, not the old truncated window. Maintain “not” in any revised captions.

## Other high-impact windows

Times refer to the unchanged WAV; unaligned windows are exact neighboring-word boundaries, not exact word timestamps. The approximate RMS is evidence against silence, not evidence that a specific number was correctly spoken. Many runs exactly cover a script numeral and plausibly arise from Whisper transcribing digits while the aligner matches literal spelled-out words, but raw full-track tokens were not retained and this explanation is not proof.

| WAV window | Check | Result |
|---|---|---|
| 17.50–18.68 | “ninety-five percent” in approved opening | Previous independent opening sample recognizes “ninety-five percent”; present PCM (−20.1 dBFS) and surrounding words match. |
| 36.62–38.70 | “twelfth, twenty twenty-six” after January | Unaligned as a group; voice signal −21.7 dBFS. Exact digits not independently verified. |
| 74.74–75.18 | “six” vehicles | Recognized and aligned; following “passed” 75.50–75.78 unaligned, voice signal −21.4 dBFS. |
| 146.88–147.16 / 210.12–210.98 | Swiss Re | Both name tokens align on first mention; repeated occurrence unmatched with voice signal −17.6 dBFS. |
| 149.98–150.80 | “two hundred twenty-one” before million miles | Unaligned as a group; voice signal −18.4 dBFS. Exact digits not independently verified. |
| 153.86–157.70 | Atlanta, Austin, Los Angeles, Phoenix, San Francisco | Each name has exact ASR token matches with times. |
| 160.60–161.16 / 162.20–162.98 | 2019 / 2026 study period | Unaligned as groups; −18.0 / −21.5 dBFS. Exact digits not independently verified. |
| 167.52–169.38 | “ninety-five point two percent” | Unaligned as a group; −18.6 dBFS. Exact number not independently verified. Prior “Waymo had” and following “fewer third-party bodily …” match. |
| 373.08–374.40 | “four thousand four hundred eighty-eight” | Unaligned as a group; −18.2 dBFS. Exact digits not independently verified. Following “potentially affected driving systems” matches. |
| 776.08–776.94 | “AVERO” | Unaligned; speech-level signal −21.6 dBFS. Exact pronunciation not verified. |

Additional single-word and spelling mismatches (including “investigators,” “robotaxis,” “brake,” “instruction,” and “tradeoff”) do not establish omissions. The only zero-length neighboring-word intervals occur for brief grammatical particles “a” at 642.96 and “to” at 698.02; ASR boundaries for such particles are not reliable.

**Editorial gate:** use the factual values in the locked script for visual labels, not guessed corrections from unmatched Whisper tokens. If independent re-transcription/listening becomes available, prioritize 36–39, 144–171, 209–213, 371–377, 583.9–591.0 and 775–778 s. Otherwise disclose those machine-audit limitations; do not report that someone listened.
