fish_add_path --path "$HOME/.local/bin"

if status is-interactive
    set -g fish_greeting ""
    set -gx PAGER "less -F -X"
    alias ls 'ls --color=auto'
    alias grep 'grep --color=auto'
    function starship_transient_prompt_func
        starship module character
    end
    if test "$TERM" != linux; and command -q starship
        starship init fish | source
        enable_transience
    end
end
