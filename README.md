# profile-assets

Assets and automation for my [GitHub profile](https://github.com/Premlawand).

`.github/workflows/profile.yml` runs every 12 hours and publishes to the `output` branch:

- `scripts/gen_cards.py`: terminal-style header, skill radar, language-mix radar and "the numbers" card
- 3D contribution calendar ([github-profile-3d-contrib](https://github.com/yoshi389111/github-profile-3d-contrib))
- contribution snake ([Platane/snk](https://github.com/Platane/snk))
- `scripts/gen_banner.py`: synthwave banner (`assets/banner-synthwave.svg`) with the pink avatar embedded
- every card is also built in a pink-purple theme (`*-pink.svg`)
- `scripts/gen_avatar.py`: original shonen-style avatar (`avatar.png` green, `avatar-pink.png` pink); the earlier calm avatars are kept as `avatar-classic*.png`
- `scripts/gen_static.py`: pink About, Certifications and Project cards in `assets/`
- `scripts/gen_hero.py`: animated hero (`assets/hero.svg`): portrait reveals top-down from darkness, name types out
- `fonts/`: Playfair Display, Inter and JetBrains Mono subsets (OFL), embedded into every card by `scripts/fonts.py`
