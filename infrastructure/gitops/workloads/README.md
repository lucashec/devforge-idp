# Application Workloads

The onboarding generator writes each application's Namespace, Deployment,
Service, optional Ingress, and Kustomize entrypoint in a name-specific
subdirectory. Argo CD Applications in `registry/applications` reconcile those
manifests after reviewed changes merge.

