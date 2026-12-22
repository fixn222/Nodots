fish_add_path -g ~/.local/bin
if type -q nvim
    set -gx EDITOR nvim
    set -gx VISUAL nvim
end

if type -q fnm
    fnm env --use-on-cd --shell fish | source   # follows .nvmrc / .node-version
end

if status is-interactive
    type -q starship; and starship init fish | source
    type -q zoxide; and zoxide init fish | source     # z <folder>
    type -q direnv; and direnv hook fish | source
    type -q fzf; and fzf --fish 2>/dev/null | source   # Ctrl+R history, Ctrl+T files, Alt+C cd

    if type -q eza
        alias ls 'eza --icons --group-directories-first'
        alias ll 'eza -l --icons --git --group-directories-first'
        alias la 'eza -la --icons --git --group-directories-first'
        alias lt 'eza --tree --level=2 --icons'
    end
    # Debian and Ubuntu use other names for these two
    type -q bat; or type -q batcat; and alias bat batcat
    type -q fd; or type -q fdfind; and alias fd fdfind
    type -q fastfetch; and alias neofetch fastfetch
    abbr -a v nvim
    abbr -a lg lazygit
    abbr -a gs git status
    abbr -a gd git diff
    abbr -a nr npm run
end

function fish_greeting
    # not inside tmux or nvim's terminal
    if type -q fastfetch; and not set -q TMUX; and not set -q NVIM
        fastfetch
    end
end
