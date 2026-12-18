# Race46 capture checklist — for creator polymath

Simple idea: UAI froze because "stay still" was the safest guess.
Race46 teaches *which way* and *how much* separately, on data we
legally own. Your part is only the recordings. Everything else is built.

## What to record (phone camera is enough)
- One action per clip, 3–6 seconds, whole body or upper body in frame
- Plain background, steady camera, good light
- Start still, do the action, end still
- Actions to start: wave, bow, point left, point right, reach up,
  crouch, turn, nod yes, shake no, clap
- 3 takes of each action = 30 clips. That is enough to start race46.

## How to send
Send the clips here in chat, or say where they are. I will:
1. Hash each clip and write its manifest entry (own_capture, consent)
2. Split train / held_out — held-out actions are never trained on
3. Run the manifest gate (`manifest_gate.py`) before any training
4. Train with direction+magnitude loss (`direction_loss.py` reference)
5. Judge only on held-out clips vs copy/still baseline — your eyes last

## Rules locked before scoring (pre-registered)
- Commercial-clean or your own capture only. No research-only sets.
- Intention is your instruction ("wave"), given to every arm equally.
- Shuffled-intention control stays shuffled at generation too.
- Win = beats copy/still on held-out AND your eyes pass it.
  Numbers alone never pass.
