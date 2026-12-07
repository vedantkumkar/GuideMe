# GuideMe release strategy

## Packages and redistribution

Start with PyInstaller one-folder and preserve replaceable Qt libraries. Evaluate Inno Setup for GuideMe-Setup.exe. Ship GuideMe-Portable.zip with a runnable EXE and its dependencies and deliver the key-free web demo separately. A signed Android APK is conditional on qualification and approval.

Apache 2.0 is preferred for application source, subject to ownership and licensing review. Audit the actual Qt DLLs, modules, plugins, models, voices and transitive binaries. Document applicable notices, corresponding library source and replacement or relinking obligations. Test standard-user install, upgrade and uninstall, portable use and compatible Qt DLL replacement. Verify final signing status and an SHA-256 for each exact artifact. Keep a last qualified artifact for rollback. [Qt LGPL obligations](https://www.qt.io/development/open-source-lgpl-obligations) · [PyInstaller license](https://pyinstaller.org/en/stable/license.html) · [Inno Setup terms](https://jrsoftware.org/files/is/license.txt)

Public publication needs a history and evidence review before configuring the remote. A local baseline commit does not constitute publication.

## Qualification and automation

Require all three native offline lessons, both live Gemini demonstrations, and dynamic recognition and TTS in the three languages. [Test strategy](TEST_STRATEGY.md)

**Windows release gate:** supported native tasks and display matrix qualified; live Gemini evidence; declared three-language voice/text results; keyboard and screen-reader checks; opt-in memory and learner-controlled help; key-free demo; reproducible candidate; clean standard-user launch; checksums and licenses. Use synthetic accounts/files in public footage. Show a real wrong branch and recovery, a real context-dependent AI decision, and a key-free path. Identify browser scenes as practice. Document internet, model-download and optional BYOK requirements.

**GitHub Actions:** run deterministic tests, schema/evidence validation and static browser checks on pull requests. Build a Windows candidate on a pinned environment. Keep permissions read-only unless a specific publishing job requires more. Pin third-party actions to reviewed commit SHAs; avoid secrets on untrusted PRs. Gate tag publication and signing on human approval. Attach version, source commit, SHA-256, notices, release notes and test matrix. Qualify the exact published binary. A hosted runner cannot establish physical monitor behavior or human usability. [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use)
