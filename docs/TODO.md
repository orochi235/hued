# TODO

- **The documented fish install cannot find named colors.** The README and the formula's caveat both
  copy `hued.fish` alone into `~/.config/fish/conf.d/`, and it reads `hued-names.sh` from the
  directory it sits in, where nothing puts one. A `.hued` that says `background=navy` therefore
  paints nothing in fish, while one written by `hued set` works because that stores the hex. Either
  have the hook also look in the installed `share/`, or have both documents say to source
  `hued.fish` from there. (found 2026-12-25 by reading the code; not yet run in fish)
