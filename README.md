# S2I pipeline POC

Push to `main`: test on the runner, build with S2I on OpenShift, deploy.
Needs OpenShift Container Platform (Kubernetes Engine does not include S2I).
Use a **private** repository.

## 1. Check the cluster

    oc get configs.imageregistry.operator.openshift.io/cluster -o jsonpath='{.spec.managementState}'

It should print `Managed`. S2I pushes to the internal registry.

## 2. Prepare the runner host (RHEL or Oracle Linux 8+)

    sudo dnf install -y git python3.12 tar policycoreutils
    curl -sSfLO https://mirror.openshift.com/pub/openshift-v4/clients/ocp/stable/openshift-client-linux.tar.gz
    sudo tar xzf openshift-client-linux.tar.gz -C /usr/local/bin oc kubectl
    oc version --client
    sudo useradd -m actions

If `oc` fails with a GLIBC error (likely on version 8), use the `rhel8` client from the same mirror.

## 3. Register the runner

In the repository: Settings > Actions > Runners > New self-hosted runner. As the `actions`
user (`sudo su - actions`), run the download and `./config.sh` commands shown there. Then
`exit` and open a root shell:

    sudo -i
    cd /home/actions/actions-runner
    ./bin/installdependencies.sh
    ./svc.sh install actions
    chcon -t bin_t runsvc.sh      # SELinux otherwise blocks the service (203/EXEC)
    ./svc.sh start

## 4. Prepare the project (once)

    oc new-project pyapp-poc
    oc apply -n pyapp-poc -f openshift/build.yaml
    oc create serviceaccount gha-deployer -n pyapp-poc
    oc policy add-role-to-user edit -z gha-deployer -n pyapp-poc
    oc create token gha-deployer -n pyapp-poc --duration=24h

`edit` is broad. It is limited to this project; narrow it before real use.

## 5. Configure GitHub

Settings > Secrets and variables > Actions:

| Type | Name | Value |
| --- | --- | --- |
| Secret | `OPENSHIFT_TOKEN` | token from step 4 (expires; recreate when it does) |
| Variable | `OPENSHIFT_SERVER` | `https://api.<cluster>:6443` |
| Variable | `OPENSHIFT_NAMESPACE` | `pyapp-poc` |

## 6. Push

    git init -b main && git add . && git commit -m "S2I POC"
    git remote add origin git@github.com:<you>/<repo>.git && git push -u origin main

## Troubleshooting

- Build logs: `oc logs -f bc/pyapp -n pyapp-poc`
- `x509` error at login: add the cluster CA to `/etc/pki/ca-trust/source/anchors/` on the
  runner, then `sudo update-ca-trust`.
- The cluster must reach registry.access.redhat.com and pypi.org to build.
