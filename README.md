# nixFiles

## Fresh install

1. Replace `hardware-configuration.nix` with the new machine's `/etc/nixos/hardware-configuration.nix` (if disks/hardware changed).
2. If cloned somewhere other than `/data/repos/nixFiles`, update `programs.nh.flake` in `configuration.nix`.
3. Rebuild and deploy dotfiles:

```sh
sudo nixos-rebuild switch --flake path:/path/to/nixFiles#FirmHandshake --option extra-experimental-features "nix-command flakes"
./deploy-dotfiles.sh
```

Afterwards, rebuild with `nh os switch`.

