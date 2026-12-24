set -l names_file "$HOMEBREW_PREFIX/share/hued-names.sh"
set -l subcommands set unset fork get mod apply where resolve pack unpack map pick
set -l keys bg fg accent accent2 accent3 branch-hue branch-lightness branch-chroma sfkey slug
set -l color_keys bg fg accent accent2 accent3
set -l mod_ops darken lighten saturate desaturate rotate complement to-gray mix lightness saturation hue

complete -c hued -f
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "set"     -d "Create or update .hued in the current directory"
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "unset"   -d "Remove a channel from .hued in the current directory"
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "fork"    -d "Materialize inherited colors into a new .hued in the current directory"
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "get"     -d "Print the resolved hex for a channel"
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "mod"     -d "Apply a pastel transform to a channel and save the result"
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "apply"   -d "Repaint the terminal to match the current .hued"
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "where"   -d "Print the path to the controlling .hued file"
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "resolve" -d "Print canonical #rrggbb hex for a color (via pastel)"
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "pack"    -d "Generate a JSON map of .hued configs from a directory tree"
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "unpack"  -d "Restore .hued files from a JSON map"
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "map"     -d "Open a page of the colors in use and pick an unused one"
complete -c hued -n "not __fish_seen_subcommand_from $subcommands" -a "pick"    -d "Pick colors interactively and print them, without touching .hued"

for sub in set get unset
  complete -c hued -n "__fish_seen_subcommand_from $sub; and not __fish_seen_subcommand_from $keys" -a "bg"               -d "Background color"
  complete -c hued -n "__fish_seen_subcommand_from $sub; and not __fish_seen_subcommand_from $keys" -a "fg"               -d "Foreground color"
  complete -c hued -n "__fish_seen_subcommand_from $sub; and not __fish_seen_subcommand_from $keys" -a "accent"           -d "Accent color"
  complete -c hued -n "__fish_seen_subcommand_from $sub; and not __fish_seen_subcommand_from $keys" -a "accent2"          -d "Second accent color"
  complete -c hued -n "__fish_seen_subcommand_from $sub; and not __fish_seen_subcommand_from $keys" -a "accent3"          -d "Third accent color"
  complete -c hued -n "__fish_seen_subcommand_from $sub; and not __fish_seen_subcommand_from $keys" -a "branch-hue"       -d "Branch minting hue range"
  complete -c hued -n "__fish_seen_subcommand_from $sub; and not __fish_seen_subcommand_from $keys" -a "branch-lightness" -d "Branch minting lightness range"
  complete -c hued -n "__fish_seen_subcommand_from $sub; and not __fish_seen_subcommand_from $keys" -a "branch-chroma"    -d "Branch minting chroma range"
  complete -c hued -n "__fish_seen_subcommand_from $sub; and not __fish_seen_subcommand_from $keys" -a "sfkey"            -d "SF Symbol name"
  complete -c hued -n "__fish_seen_subcommand_from $sub; and not __fish_seen_subcommand_from $keys" -a "slug"             -d "Short name for tools to show"
end
complete -c hued -n "__fish_seen_subcommand_from mod; and not __fish_seen_subcommand_from bg fg" -a "bg" -d "Background channel"
complete -c hued -n "__fish_seen_subcommand_from mod; and not __fish_seen_subcommand_from bg fg" -a "fg" -d "Foreground channel"
complete -c hued -n "__fish_seen_subcommand_from mod; and not __fish_seen_subcommand_from $mod_ops" -a "$mod_ops"

complete -c hued -n "__fish_seen_subcommand_from pack"   -a "(__fish_complete_directories)"
complete -c hued -n "__fish_seen_subcommand_from pack"   -a "-o" -d "Output file"
complete -c hued -n "__fish_seen_subcommand_from map"    -a "(__fish_complete_directories)"
complete -c hued -n "__fish_seen_subcommand_from map"    -a "--no-open" -d "Print the URL instead of opening a browser"
complete -c hued -n "__fish_seen_subcommand_from unpack" -a "*.json"
complete -c hued -n "__fish_seen_subcommand_from unpack" -a "--force" -d "Overwrite existing .hued files"
complete -c hued -n "__fish_seen_subcommand_from unpack" -a "--dry-run" -d "Say what would happen to each path, writing nothing"
complete -c hued -n "__fish_seen_subcommand_from unpack" -a "--from" -d "The manifest's directory that --to stands in for"
complete -c hued -n "__fish_seen_subcommand_from unpack" -a "--to" -d "Where the paths under --from go"

if test -f "$names_file"
  complete -c hued -n "__fish_seen_subcommand_from set; and not __fish_seen_subcommand_from branch-hue branch-lightness branch-chroma sfkey slug" \
    -a "(grep -o '^ *\[[^]]*\]' $names_file | tr -d '[] ' | grep -v '^xkcd:')"
  complete -c hued -n "__fish_seen_subcommand_from resolve" \
    -a "(grep -o '^ *\[[^]]*\]' $names_file | tr -d '[] ' | grep -v '^xkcd:')"
end
