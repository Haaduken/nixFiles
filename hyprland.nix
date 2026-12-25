{ lib, pkgs, ... }:

let
  caelestiaShell = pkgs.caelestia-shell.overrideAttrs (old: {
    # Use the user-local overlay in ~/.config/quickshell/caelestia.
    postInstall = builtins.replaceStrings
      [ ''--add-flags "-p $out/share/caelestia-shell"'' ]
      [ ''--add-flags "-c caelestia"'' ]
      old.postInstall;
  });
in
{
  programs.hyprland = {
    enable = true;
    withUWSM = false;
  };
  programs.fish.enable = true;
  programs.dconf.enable = true;

  hardware.bluetooth.enable = lib.mkDefault true;
  services.power-profiles-daemon.enable = lib.mkDefault true;
  security.polkit.enable = true;
  security.pam.services.hyprdot-lock = {};

  hardware.graphics.enable = true;

  users.users."hmajeed".extraGroups = [ "video" "audio" ];

  xdg.portal = {
    enable = true;
    extraPortals = [ pkgs.xdg-desktop-portal-gtk ];
  };

  environment.systemPackages = with pkgs; [
    caelestiaShell
    caelestia-cli
    hyprpolkitagent
    awww
    kitty
    fish
    starship
    python3
    curl
    pavucontrol
    brightnessctl
    libnotify
    wl-clipboard
    cliphist
    grim
    slurp
    swappy
    playerctl
    kdePackages.dolphin
    kdePackages.kio-extras
    kdePackages.breeze
    kdePackages.breeze-icons
    kdePackages.breeze-gtk
    qt6.qtimageformats
    qt6.qtsvg
  ];

  fonts.packages = with pkgs; [
    noto-fonts
    noto-fonts-cjk-sans
    noto-fonts-color-emoji
    jetbrains-mono
    material-symbols
    rubik
    nerd-fonts.caskaydia-cove
  ];
}
