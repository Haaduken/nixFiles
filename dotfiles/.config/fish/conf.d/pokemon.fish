if status is-interactive
    if command -q pokemon-colorscripts
        if test (random 1 100) -le 10
            pokemon-colorscripts --random --shiny
        else
            pokemon-colorscripts --random
        end
    end
end
