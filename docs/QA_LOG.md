# Questions and answers — 29 Dec 2026

## Do they use AI video generators?

No. An AI coding agent (Claude) writes Three.js and Blender scenes in code and renders them locally. The voice comes first, and word timings drive the animation. The camera follows strict rules.

## Is Muse's research right?

Mostly. CB's package has no physics engine or cloth simulator. Its cloth "gravity" is a redraw toward the floor plus a damped-spring lag that settles in 8–12 frames. Muse was wrong that 1080×1920 is the maximum: PulpSnip delivers 1440×2560. It was also wrong that V1.5 costs $49: it costs $29. It cited some tools we don't have.

## Is the layered blank-NPC theory right?

Yes. Start with one blank, white-headed, rigged base body. Swap the face decal, hair or hat, clothes, and scarf as layers.

## Is the look realistic or stylized?

The world is near-photoreal: scanned-style PBR materials, overcast lighting, haze, and shallow depth of field. The characters are hybrid, with a 2D face sprite, thick dark outlines on characters only, and realistic costume materials. The guess that they use Unreal Engine 5 is unverified.

## Do they build everything from scratch with Claude?

Probably the geometry and animation are written in code, combined with real photo textures. Our plan is the same: code-built scenes plus real CC0 textures.

## What if there is no money for Claude or cloud rendering?

Use free tools only. No paid GPUs.

## Where do we render?

We tried the bot's computer and GitHub Actions. Both work, and both are CPU-only. Rendering then moved to the owner's laptop, which has Blender 5.3 and an AMD graphics card. The score drop in v3 came from a Blender 5.3 API change that skipped the color grade, not from GitHub.

## Why does ours look plastic?

There is no fabric texture, the outline is thin instead of a thick outline around the whole silhouette, the lighting is flat, and the head is too boxy. The blur in our reference was only a bad frame grab. Don't copy it.

## Epic / Megascans

Epic sign-up failed on the captcha. Megascans would only help moderately because Poly Haven covers the assets we need. We skipped Epic for now.

## CB paid courses

The paid CB courses were not bought: Premium Ricks Clips V1.5 ($29) and the ROBLOX courses ($29 / $49).

## Standing rules

- Only 10/10 counts: match the reference 1:1.
- Match still frames before rendering video.
- Never use CB's free Lite NPCs.
- Add every mistake as a rule in [RULES.md](RULES.md).
