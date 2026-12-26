fish_add_path --path "$HOME/.local/bin"

function bootToWindows
    if not command -q efibootmgr
        echo "efibootmgr is unavailable" >&2
        return 127
    end

    set -l windows_id (efibootmgr | sed -n 's/^Boot\([0-9A-F]\{4\}\).*Windows Boot Manager.*/\1/p' | head -n 1)
    if test -z "$windows_id"
        echo "Windows Boot Manager was not found in the EFI variables" >&2
        return 1
    end

    echo "Rebooting into Windows..."
    sudo efibootmgr --bootnext "$windows_id"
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
