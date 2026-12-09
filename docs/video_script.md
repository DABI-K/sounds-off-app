# Something Sounds Off: video script (about 4 minutes)

**Format:** a product demo for a stakeholder, a podcast producer deciding whether their team should use the tool.
The app runs in the browser throughout. **No code and no terminal on screen.**
**Speakers:** Eungdap (E) and Jinyi (J). Swap lines freely.

## Before you record

1. Use the public app, https://sounds-off.streamlit.app/, so nothing needs starting. Open it about a minute before
   you record and check one clip, because the free server sleeps and the first check takes about 30 seconds.
2. Open the app in a clean browser window, zoomed to 110 to 125% so text is readable on video.
3. Have these ready:
   - **Main clip:** record a new 5 to 8 second phone voice memo where you speak too loudly, close to the mic, so it
     clips. If it doesn't come out as clipping, use the backup instead and keep going.
   - **Backup main clip:** `ML-Project/data/raw/team/real_test/clipping/clipping_A_phone_29.wav` (the model is
     100% sure, and right). Upload it with **Upload a file**.
   - **Honesty clip:** `ML-Project/data/raw/team/real_test/clean/clean_A_phone_02.wav`, a clean recording of ours that the model calls background
     noise at 93%, which is a confident mistake.
4. Record the screen with QuickTime (File > New Screen Recording) or Zoom, with both of you on audio.

## Script

**0:00 to 0:30. The problem** (app open on "Check a recording")

> E: If you edit podcasts or videos, you know these four problems: wind on the mic, electrical hum, clipping when
> someone talks too loud, and background noise from a fan or traffic. Each one needs a different fix, and today you
> find out which one by listening.
>
> J: Something Sounds Off listens for you. It names the most likely problem, tells you how to fix it, and, which is just
> as important, tells you how far to trust its answer.

**0:30 to 2:15. One task from start to finish: a guest's recording that sounds wrong**

> E: Say a guest sends us this voice memo from their phone. It sounds harsh. Let's check it.

- Choose **Upload a file** and drop in the main clip (or the backup file). Press play for two
  seconds so the viewer hears it, then **Check this recording**.

> E: It says **most likely clipping**: the loud parts are cut flat because the recording level was too high. And it
> tells us what to do: run a de-clipper, and next time turn the input gain down.
>
> J: Now the part we care about most: **how sure is it?** The model says 100%. The next two numbers are the ones that
> matter, because they come from our own real recordings: answers this confident were right 88% of the time, and every
> time it said "clipping" it was right.

- Scroll to the probability bars.

> J: These bars show its probability for every problem, not just the winner, so you can see whether it had a close
> second choice.

- Scroll to the spectrogram and the map.

> E: This is what it actually listened to: the 3 seconds with the most talking, drawn as a picture of sound. And this
> map places our clip among everything the model has seen. The faint dots are its training clips, the outlined
> shapes are real recordings. Our clip sits right in the clipping cloud, which is one more reason to believe it.

**2:15 to 3:00. When the model is wrong, the app says so**

- **Upload a file** > the honesty clip (`clean_A_phone_02.wav`) > **Check this recording**.

> J: Here's a recording of ours that's actually clean. The model is 93% sure it's background noise, and it's wrong.
> But look at what the app does: it says **"Possibly"** instead of "Most likely", the "Real: noise" number shows a
> noise answer was right only 31% of the time on real recordings, and it tells us to **listen first** before fixing
> anything.
>
> E: So the tool never hides a weak answer behind a confident number.

**3:00 to 3:45. How well it works**

- Under "How sure is it?", click the link **How we measured these numbers**. It opens How well it works.

> E: After the mid-term, our feedback asked for more explanation and for links between the views, so now any number
> on the result links to the page behind it, and every page has plain-language notes. Here's the honest scorecard. The model learned only from defects we added to clean speech by script. On those
> synthetic clips it scores 0.78. On 121 real phone recordings it scores 0.48. That's five times better than
> guessing, but a big drop.
>
> J: This chart is the practical takeaway. When it's 80% sure or more, it was right 88% of the time. Below that, only
> about 30%. And this table shows where: clipping is excellent, while real hum gets mistaken for noise.

- Optionally open **Where it fails** for two seconds to show the list of its most confident mistakes.

**3:45 to 4:15. The recommendation**

> E: So for your team: use it today to catch clipping, and as a fast first pass that flags which recordings to listen
> to. Don't let it apply fixes on its own yet.
>
> J: Next we'd add a few real hum and room-tone recordings to its training, which should fix its two biggest
> mistakes. Thanks for watching.

## Checks before you upload

- Length is 3 to 5 minutes, the app is visible the whole time, and no code or terminal is shown.
- The numbers you say match the app on screen. They come from the model, so they will not change between takes.
- If your new main clip gets a different answer, say what the app shows. An honest result is the point of the demo.
