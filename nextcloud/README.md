# NextCloud

Using [`nextcloud-aio-helm-chart`](https://github.com/nextcloud/all-in-one/tree/main/nextcloud-aio-helm-chart)

> [!MPORTANT]
>
> This chart and its values are not stable.
> Every update must start with a quick review of the changes.

Get the repo

```sh
git clone https://github.com/nextcloud/all-in-one.git
```

The chart does not handle our case of local storage and thus required node affinity.
For this reason, we'll edit the templates and install for that local copy.

When upating, first reset and update the repo

```sh
cd all-in-one/ && git reset --hard && git pull && cd -
```

Then check whether new PVCs has been created by comparing repo and kube

```sh
kubectl get pvc -o wide -n nextcloud
ls -l all-in-one/nextcloud-aio-helm-chart/templates/*-persistentvolumeclaim.yaml
```

If there are new ones, manually create-and-apply matching PVs.

Then, run the script to fix the template

```sh
python ./set-affinity.py
```

You can now proceed with the helm upgrade

```sh
helm upgrade \
	nextcloud ./all-in-one/nextcloud-aio-helm-chart/ \
	--namespace nextcloud \
	--values nextcloud.values.yaml \
	--values nextcloud.values.secret.yaml
```

