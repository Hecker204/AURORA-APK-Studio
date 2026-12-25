# Authorized-use policy

AURORA is intended for APKs you own or are explicitly authorized to inspect or modify.

Allowed workflows include static inspection, archive extraction, debugging, rebuilding your own application, signing test builds, and testing your own ad/premium configuration.

AURORA intentionally does not provide patches that defeat another developer's subscription, payment, license verification, access controls, or advertising/monetization. For an app you own, implement ad-free and premium-test behavior in source code or build flavors and rebuild it through your normal development pipeline.

Always keep an untouched backup. Rebuilt APKs are signed with a different key unless you use your own original signing key; Android will generally not install them as an update over the original app.
