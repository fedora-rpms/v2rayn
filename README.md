# v2rayN for Fedora

Copr packaging for the [v2rayN 8.0.7 desktop client](https://github.com/2dust/v2rayN/releases/tag/8.0.7).
Upstream marked this tag as a prerelease. The RPM uses the version from
`Directory.Build.props`.

## Copr SCM

| Setting | Value |
| --- | --- |
| Clone URL | `https://github.com/fedora-rpms/v2rayn.git` |
| Committish | `main` |
| Subdirectory | Leave empty |
| Spec file | `v2rayn.spec` |
| Source build method | `make srpm` (`make_srpm`) |
| Fedora chroots | 44, 45, Rawhide |
| Architectures | x86_64, aarch64 |

From the checkout root on Fedora, prepare one source RPM for all targets.

```sh
make -f .copr/Makefile srpm spec=v2rayn.spec outdir="$PWD/out"
```

The [Copr SCM builder](https://docs.copr.fedorainfracloud.org/user_documentation.html#scm)
downloads the tagged source, the exact GlobalHotKeys submodule revision,
official Xray and sing-box Linux release archives, routing data and NuGet
packages. The two manifests in `.copr/` pin every download by SHA-256.
The SRPM includes both architectures. Binary builds restore from a local
NuGet feed with a clean package cache and publish the Avalonia GUI with
Fedora's .NET 10 SDK and apphost. They need no network access.

## Desktop integration

Run `v2rayn` or select **v2rayN** in the application menu. The application
uses Fedora's .NET runtime, SQLite and Noto fonts. Its AvaloniaEdit controls
use the editor's open base theme with resources from Semi. This avoids
redistributing the separately licensed Semi.Avalonia.AvaloniaEdit add-on.

The path `/usr/lib/v2rayN` lets upstream recognize a package-managed install.
Update the GUI with DNF. Settings and logs live under
`$XDG_DATA_HOME/v2rayN` (normally `~/.local/share/v2rayN`). Upstream seeds
missing routing files in the profile and preserves local updates.

The client looks for Xray and sing-box in the following order.

1. Per-user cores under `bin/xray` or `bin/sing_box` in the profile.
2. System executables in `/usr/bin`.
3. Private executables in `/usr/lib/v2rayN/cores` supplied by this RPM.

Keeping the fallback cores outside the data directory lets DNF update them
without copying binaries into each profile. Existing per-user core updates
continue to take precedence. TUN uses the upstream sudo prompt. The package
does not install a privileged service, grant capabilities or alter sudoers.

## Updating

- Verify the new tag, version and GlobalHotKeys gitlink. Change the spec
  and `.copr/sources.sha256` together. Check the patch against a clean tree.
- Check upstream core release checksums for both architectures. Routing
  files are architecture independent and come from a pinned commit in
  [v2rayN-core-bin](https://github.com/2dust/v2rayN-core-bin/tree/8f49772a9dd37b3e1c9d7806988c491eaf466d3b/v2rayN-linux-64/bin).
- If package references change, restore the patched Release project with
  the spec's MSBuild flags in a clean cache against NuGet.org. Record each
  resolved package from all four `project.assets.json` files in
  `.copr/nuget.lock` as `sha256 PackageId/version`. Review new licenses
  and refresh the bundled provides from the published `v2rayN.deps.json`.
- Check a clean offline rebuild. The spec validates the desktop file,
  published runtime, native libraries, locale, routing files and core versions.

This is a Copr recipe with prebuilt runtime dependencies. The Fedora
guidelines on [bundling](https://docs.fedoraproject.org/en-US/packaging-guidelines/#bundling)
and [build-time network access](https://docs.fedoraproject.org/en-US/packaging-guidelines/#_build_time_network_access)
describe the considerations for an official Fedora submission.
