fish_add_path --path "$HOME/.local/bin"

function bootwindows
    if not command -q bootctl
        echo "bootctl is unavailable" >&2
        return 127
    end

    echo "Rebooting into Windows..."
    sudo bootctl set-oneshot windows.conf
    and sudo systemctl reboot
end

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
