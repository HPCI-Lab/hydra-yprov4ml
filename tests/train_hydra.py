from __future__ import annotations

import math
import time

import hydra
from omegaconf import DictConfig
import yprov4ml


@hydra.main(version_base=None, config_path="conf", config_name="config")
def main(cfg: DictConfig) -> float:
    epochs = int(cfg.training.epochs)
    lr = float(cfg.training.lr)
    final_loss = 0.0

    for step in range(epochs):
        loss = (1.0 / (step + 1)) + lr * 100.0
        val_acc = 1.0 - math.exp(-0.6 * (step + 1))

        # YProv4MLCallback starts/ends the run and logs config params;
        # call prov4ml.log_metric directly inside the training loop for step metrics.
        try:
            yprov4ml.log_metric("loss", loss, step=step)
            yprov4ml.log_metric("acc", val_acc, step=step)
        except Exception:
            pass

        final_loss = loss
        time.sleep(0.05)

    return final_loss


if __name__ == "__main__":
    main()