<div align="center">
  <a href="https://github.com/HPCI-Lab">
    <img src="./assets/HPCI-Lab.png" alt="HPCI Lab Logo" width="100" height="100">
  </a>

  <h3 align="center">yProv4ML Hydra Plugin</h3>

  <p align="center">
     A ![Hydra](https://hydra.cc/) plugin that provides automatic provenance tracking for machine learning experiments using ![yProv4ML](https://github.com/HPCI-Lab/yProv4ML). 
    <br />
    <br />
    <a href="https://github.com/HPCI-Lab/hydra-yprov4ml/issues/new?labels=bug&template=bug-report---.md">Report Bug</a>
    &middot;
    <a href="https://github.com/HPCI-Lab/hydra-yprov4ml/issues/new?labels=enhancement&template=feature-request---.md">Request Feature</a>
  </p>
</div>

<br />

[![Contributors](https://img.shields.io/github/contributors/HPCI-Lab/hydra-yprov4ml?style=for-the-badge)](https://github.com/HPCI-Lab/hydra-yprov4ml/graphs/contributors)
[![Forks](https://img.shields.io/github/forks/HPCI-Lab/hydra-yprov4ml?style=for-the-badge)](https://github.com/HPCI-Lab/hydra-yprov4ml/network/members)
[![Stars](https://img.shields.io/github/stars/HPCI-Lab/hydra-yprov4ml?style=for-the-badge)](https://github.com/HPCI-Lab/hydra-yprov4ml/stargazers)
[![Issues](https://img.shields.io/github/issues/HPCI-Lab/hydra-yprov4ml?style=for-the-badge)](https://github.com/HPCI-Lab/hydra-yprov4ml/issues)
[![GPLv3 License](https://img.shields.io/badge/LICENCE-GPL3.0-green?style=for-the-badge)](https://opensource.org/licenses/)


Part of the yProv suite, this plugin integrates into Hydra's callback and configuration search path mechanisms to automatically record experiment parameters, execution metadata, system metrics, and W3C PROV-compliant provenance graphs without modifying training code.

---

## Requirements

- Python >= 3.9
- `hydra-core >= 1.3.0`
- `omegaconf >= 2.3.0`
- `yprov4ml >= 4.0.0` (from `HPCI-Lab/yProv4ML`)

---

## Installation

Clone this repository and install the package into your Python environment:

```bash
git clone https://github.com/HPCI-Lab/hydra-yprov4ml.git
cd hydra-yprov4ml
pip install -e .
```

### 3. Verify Registration

Confirm that Hydra discovers the plugin and its bundled configuration search path:

```bash
python your_app.py --info plugins
python your_app.py --info searchpath
```

`YProv4MLSearchPathPlugin` should appear in the active plugins list, and `pkg://hydra_plugins.yprov4ml.conf` should appear in the search path.

---

## Configuration

The plugin bundles a default callback configuration under `hydra/callbacks/yprov4ml.yaml`:

```yaml
# @package _global_
hydra:
  callbacks:
    yprov4ml:
      _target_: hydra_plugins.yprov4ml.callback.yProv4MLCallback
      experiment_name: ${hydra.job.name}
      prov_dir: ${hydra.runtime.output_dir}
      prov_user_namespace: https://hydra.cc/
      save_after_n_logs: 100
      collect_all_processes: false
      metrics_file_type: csv
      use_compressor: false
      create_graph: true
      create_svg: true
      create_card: true
      create_ro_crate: false
      log_config_params: true
      param_prefix: cfg
      log_system_metrics_on_end: true
      hook_pytorch: true
      system_metrics_every_n_steps: 50
```

### Callback Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `experiment_name` | `str` | `${hydra.job.name}` | Name assigned to the `yprov4ml` experiment. |
| `prov_dir` | `str` | `${hydra.runtime.output_dir}` | Directory where provenance files and artifacts are saved. |
| `prov_user_namespace` | `str` | `https://hydra.cc/` | PROV namespace URI used for generated entities and activities. |
| `save_after_n_logs` | `int` | `100` | Number of buffered log entries before flushing to disk. |
| `collect_all_processes` | `bool` | `false` | Whether to collect provenance across all distributed processes. |
| `metrics_file_type` | `str` | `csv` | Serialization format for logged metrics (`csv`, `zarr`, etc.). |
| `use_compressor` | `bool` | `false` | Enable compression for metric storage. |
| `create_graph` | `bool` | `true` | Generate the PROV-JSON provenance graph upon run completion. |
| `create_svg` | `bool` | `true` | Render an SVG visualization of the provenance graph. |
| `create_card` | `bool` | `true` | Generate an experiment summary card on run completion. |
| `create_ro_crate` | `bool` | `false` | Package provenance outputs as an RO-Crate archive. |
| `log_config_params` | `bool` | `true` | Flatten and log the resolved Hydra configuration as parameters. |
| `param_prefix` | `str` | `cfg` | Key prefix used when flattening Hydra configuration parameters. |
| `log_system_metrics_on_end` | `bool` | `true` | Record hardware/system metrics at job termination. |
| `hook_pytorch` | `bool` | `true` | Automatically instrument PyTorch `DataLoader` and `Optimizer` steps. |
| `system_metrics_every_n_steps` | `int` | `50` | Interval (in optimizer steps) for logging system metrics (`0` disables). |

---

## Usage

### Single Run

Include `yprov4ml` in the `defaults` list of your Hydra `config.yaml`:

```yaml
defaults:
  - /hydra/callbacks: [yprov4ml]
  - _self_

...

hydra:
  run:
    dir: outputs/${now:%Y-%m-%d}/${now:%H-%M-%S}
```

---

## Output Structure

Upon job completion, `yProv4ML` writes provenance files into `prov_dir` (by default `${hydra.runtime.output_dir}`):

```text
outputs/<date>/<time>/
├── .hydra/
│   ├── config.yaml
│   ├── hydra.yaml
│   └── overrides.yaml
├── provgraph_<experiment_name>_GR0.json
├── provgraph_<experiment_name>_GR0.svg
└── metrics_GR0/
    └── ...
```

---

## License

This project is distributed under the GNU General Public License v3.0 (GPL-3.0), consistent with the yProv4ML suite.
