{ pkgs, ... }:

let
  sddmAstronaut = pkgs.sddm-astronaut.override {
    embeddedTheme = "pixel_sakura";
  };
in
{
  services.displayManager = {
    defaultSession = "hyprland";
    gdm.enable = false;
    sddm = {
      enable = true;
      wayland.enable = true;
      theme = "sddm-astronaut-theme";
      extraPackages = [ sddmAstronaut ];
      settings.General.InputMethod = "qtvirtualkeyboard";
    };
  };

  environment.systemPackages = [ sddmAstronaut ];
  fonts.packages = [ sddmAstronaut ];
}
