# Wild Companion Documentation

Home Atlas is a native DS companion mod for Peanuts Native. Start with the setup guide if you want to use the release; start with Building if you want to work on the source.

## Use The Companion

| Guide | Covers |
| --- | --- |
| [Setup](SETUP.md) | Installation, updates, backups, permissions and rollback |
| [Compatibility](COMPATIBILITY.md) | Tested configuration, host flavor and known food-healing issue |
| [Privacy](PRIVACY.md) | Local observations, explicit game actions and permissions |
| [Screenshots](SCREENSHOTS.md) | Actual device capture context and image provenance |

## Work On The Source

| Guide | Covers |
| --- | --- |
| [Building](BUILDING.md) | Toolchains, separately obtained heading font, native build, Peanuts package and source archives |
| [Architecture](ARCHITECTURE.md) | Original foundation, Home map adapter, runtime flavor and FPS readings |
| [Validation](VALIDATION.md) | Source/native checks, bounded device observations and pending coverage |
| [Contributing](../CONTRIBUTING.md) | Reports, local checks and change-review expectations |
| [Security](../SECURITY.md) | Private reporting and helper/action boundaries |

## Reference Records

- [Machine-Readable Compatibility](../compatibility.json)
- [Fork & Upstream Provenance](../fork.json)
- [Pinned Original Dependency Hashes](../native-mod/original-source-lock.json)
- [Recorded Upstream Fixture Results](upstream-test-results.json)
- [Release History](../CHANGELOG.md)
- [Third-Party Notices](../THIRD_PARTY_NOTICES.md)

The repository retains shared resources under `app/src/main/assets/`, original source under `upstream-companions/` and `vendor/`, and the pinned baseline under `baseline/`. These are build/provenance inputs. The current delivery remains the Peanuts `.dsmod.zip`; `native-migration/` is the current packaging step, and its generated output is ignored by Git.

[Back To The Project Overview](../README.md)
