# Argo CD Applications

The onboarding workflow writes one Argo CD `Application` manifest per validated
app contract into this directory. Platform-owned Applications, including the
Phase 6 observability stack, are also registered here. The root GitOps
Application recursively reconciles these manifests after their pull request
is merged.

