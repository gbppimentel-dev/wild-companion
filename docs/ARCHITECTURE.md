# Architecture

## Original Foundation

`native-mod/original-source-lock.json` pins 108 original backend/ABI/helper dependencies. The presentation adapter includes the original BOTW translation unit verbatim. Its 1,096 original actions, load plans, payloads and safety gates remain defined. The baseline package is a build input, not a game dump.

## Home Map Adapter

`native-mod/native/home_map.h` embeds the original FullHyrule UI in Ready/Home. `HomeMapMemory` preserves its popup/tool/selection state only across same-epoch World samples. Map actions and pending map/warp work temporarily see the logical Map page; ordinary Ready, Inventory and Quest actions keep their real identities. Aux-present, context, ownership, epoch, freshness and original native-helper checks remain in force.

The original replay recorder retains its source HostApi pointer between samples. The proxy is therefore stored in the session (`Presentation.host_copy`), not on the stack. The real bridge API is restored before ordinary Ready actions. Keep the scope/epoch/palette tests when changing this adapter.

Pan/pinch/reset use the host's existing map-view engine. Smooth position sampling is display-only and is not substituted for action validation. The original Map page is retained internally for compatibility, although its Home tab is disabled.

## Runtime Flavor

The Peanuts build rehosts package paths and uses `fork` followed immediately by `execve`/`_exit` for the passive bootstrap. Do not replace it with the Eden adapter's `posix_spawn`: Android's shared-address-space spawn path can disturb ART/host signal bookkeeping. The child performs no C++, JNI, allocation or logging before exec.

Controller observation is passive; native explicit gameplay actions still use the original guarded game-thread helper. The game HUD suppression opt-in stays disabled.

## FPS

The Peanuts counter comes from the loaded host's exported `nxhost_fps`: index 1 counts images presented to the swapchain, including LSFG output, and the host enforces freshness. This is the source of Peanuts' own overlay, not a multiplication of game FPS. The diagnostic SurfaceFlinger output counter is kept separate; those counts are not interchangeable.

## Data And Artwork

The manifest resolves most game maps, icons, text and live fonts from the user's installation. Generated slate/glyph/heading assets are separate from game state. The Hylia font file is obtained from its creator for local builds and is not redistributed here. See THIRD_PARTY_NOTICES.md for the retained original asset and font notices.
