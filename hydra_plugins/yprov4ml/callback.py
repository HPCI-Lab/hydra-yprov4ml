from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

from hydra.core.utils import JobReturn
from hydra.experimental.callback import Callback
from omegaconf import DictConfig, ListConfig, OmegaConf
import yprov4ml

log = logging.getLogger(__name__)


def _flatten_config(cfg: Any, prefix: str = "", sep: str = ".") -> dict[str, Any]:
    """Flatten OmegaConf containers into key-value pairs for prov4ml.log_param."""
    flattened: dict[str, Any] = {}
    if isinstance(cfg, DictConfig):
        for key, value in cfg.items():
            full_key = f"{prefix}{sep}{key}" if prefix else str(key)
            flattened.update(_flatten_config(value, prefix=full_key, sep=sep))
    elif isinstance(cfg, ListConfig):
        flattened[prefix] = str(OmegaConf.to_container(cfg, resolve=True))
    else:
        flattened[prefix] = cfg
    return flattened


class yProv4MLCallback(Callback):
    """Hydra callback that manages a yProv4ML provenance run for each job."""

    def __init__(
        self,
        experiment_name: str = "hydra_experiment",
        prov_dir: str | None = None,
        create_graph: bool = False,
        create_svg: bool = False,
        create_card : bool = False, 
        log_config_params: bool = True,
        param_prefix: str = "cfg",
        log_system_metrics_on_end: bool = True,
    ) -> None:
        self.experiment_name = experiment_name
        self.prov_dir = prov_dir
        self.create_graph = create_graph
        self.create_svg = create_svg
        self.create_card = create_card
        self.log_config_params = log_config_params
        self.param_prefix = param_prefix
        self.log_system_metrics_on_end = log_system_metrics_on_end
        self._active = False

    def _safe_log_param(self, key: str, value: Any) -> None:
        if value is None:
            value = "None"
        try:
            yprov4ml.log_param(key, value)
        except Exception as exc:
            log.debug("Skipping yProv4ML param '%s': %s", key, exc)

    def on_job_start(self, config: DictConfig, **kwargs: Any) -> None:
        save_path = self.prov_dir or str(Path.cwd())
        os.makedirs(save_path, exist_ok=True)

        yprov4ml.start_run(
            experiment_name=self.experiment_name,
            prov_user_namespace="https://hydra.cc/", 
            provenance_save_dir=save_path,
        )
        self._active = True

        if self.log_config_params:
            resolved = OmegaConf.to_container(config, resolve=True, throw_on_missing=False)
            flat_params = _flatten_config(
                OmegaConf.create(resolved),
                prefix=self.param_prefix,
            )
            for key, value in flat_params.items():
                self._safe_log_param(key, value)

    def on_job_end(self, config: DictConfig, job_return: JobReturn, **kwargs: Any) -> None:
        if not self._active:
            return

        try:
            status_name = getattr(job_return.status, "name", str(job_return.status))
            self._safe_log_param("hydra.job_status", status_name)
            if job_return.return_value is not None:
                self._safe_log_param("hydra.return_value", str(job_return.return_value))

            if self.log_system_metrics_on_end:
                try:
                    yprov4ml.log_system_metrics(context="END", step=0)
                except Exception as exc:
                    log.debug("Could not log final system metrics: %s", exc)
        finally:
            try:
                yprov4ml.end_run(
                    create_graph=self.create_graph,
                    create_svg=self.create_svg,
                    create_card=self.create_card,
                )
            finally:
                self._active = False