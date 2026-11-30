from __future__ import annotations

from hydra.core.config_search_path import ConfigSearchPath
from hydra.plugins.search_path_plugin import SearchPathPlugin


class yProv4MLSearchPathPlugin(SearchPathPlugin):
    """Registers the bundled yProv4ML Hydra configuration package."""

    def manipulate_search_path(self, search_path: ConfigSearchPath) -> None:
        search_path.append(
            provider="hydra-yprov4ml",
            path="pkg://hydra_plugins.yprov4ml.conf",
        )