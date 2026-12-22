from abc import ABC

import matplotlib.pyplot as plt

PIPELINE_DIAGRAM = True
try:
    from matplotlib.sankey import Sankey
except ImportError:
    PIPELINE_DIAGRAM = False

__all__ = [
    "TopDownICXPloter",
    "TopDownSPRPloter",
    "TopDownEMRPloter",
    "TopDownGNRPloter",
    "TopDownDMRPloter",
    "TopDownCWFPloter",
]


class BaseTopDownPloter(ABC):
    cate_map = None

    def __init__(self, emon_data, title=None):
        self.src_data = emon_data
        self.set_title(title)

    def set_title(self, title):
        self.title = title

    def _filter(self, sub_category):
        col = self.cate_map[sub_category].keys()
        data = self.src_data[col]

        data = data.rename(self.cate_map[sub_category])
        data[data <= 0] = 0
        return data

    def set_canvas(self, x=16, y=9):
        self.fig, self.axs = plt.subplots(2, 2, figsize=(x, y))
        if self.title is not None:
            self.fig.suptitle(
                self.title,
                fontsize=10,
                fontweight="bold",
            )
        plt.tight_layout()
        self._canvas_ready = True

    def toplevel(self):
        toplevel = self._filter("top")
        toplevel = toplevel.sort_values()
        values = toplevel * 100 / toplevel.sum()

        ax = self.axs[0][0]
        ax.set_title("Top level", fontsize=8)

        if PIPELINE_DIAGRAM:  # pipeline diagram chat
            ax.set_frame_on(False)
            ax.set(xticks=[], yticks=[])

            values = values * -1
            sankey = Sankey(
                ax=ax,
                format="%.1f",
                unit="%",
                scale=0.0015,
                offset=0.1,
                flows=[
                    100,
                    values["Frontend Bound"],
                    values["Backend.memory Bound"],
                    values["Backend.core Bound"],
                    values["Bad Speculation"],
                    values["Retiring"],
                ],
                labels=[
                    "",
                    "Frontend\nBound",
                    "Backend\n(Memory)",
                    "Backend\n(Core)",
                    "BadSpeculation",
                    "Retiring",
                ],
                orientations=[0, -1, 1, 1, -1, 0],
                patchlabel="Pipeline\nstalled",
                facecolor="deepskyblue",
            )

            chat = sankey.finish()
            ax.set_aspect("equal", adjustable="box")
            chat[0].text.set_fontsize(8)
            for i in chat[0].texts:
                i.set_fontsize(6)

            if values["Retiring"] > -30:
                chat[0].texts[-1].set_color("r")

        else:  # pi diagram chat
            values.plot.pie(
                ax=ax,
                autopct="%1.1f%%",  # shadow=True,
                startangle=90,
                fontsize=6,
                # explode=(0, 0, 0, 0.1)
            )
            ax.set_ylabel("")

        # plt.tight_layout()

    def backend_bound(self):
        data = self._filter("backend")
        data = data.sort_values()

        ax = self.axs[1][0]
        ax.set_title("Backend bound", fontsize=8)
        ax.set_aspect("auto")

        data.plot.pie(
            ax=ax,
            autopct="%1.1f%%",  # shadow=True,
            startangle=90,
            fontsize=6,
        )

        ax.set_ylabel("")
        # plt.tight_layout()

    def cache_hierarchy(self):
        data = self._filter("memory")

        ax = self.axs[0][1]
        ax.set_title("Cache Hierarchy", fontsize=8)
        ax.set_aspect("auto")

        data.plot.pie(
            ax=ax,
            autopct="%1.1f%%",  # shadow=True,
            startangle=90,
            fontsize=6,
            # explode=(0, 0, 0, 0.1)
        )
        ax.set_ylabel("")

        # plt.tight_layout()

    def ports(self):
        data = self._filter("ports")

        ax = self.axs[1][1]
        ax.set_title("Port utilizations(%)", fontsize=8)
        ax.set_aspect("auto")

        data.plot.bar(ax=ax, fontsize=6)

        ax.grid(True)
        ax.set_ylim(0, 100)
        ax.set_xlabel("")
        ax.set_ylabel("%")

        # plt.tight_layout()

    def plot(self):
        if not self._canvas_ready:
            self.set_canvas()

        self.toplevel()
        self.ports()
        self.backend_bound()
        self.cache_hierarchy()


class TopDownICXPloter(BaseTopDownPloter):
    cate_map = {
        "top": {
            "metric_TMA_Frontend_Bound(%)": "Frontend Bound",
            "metric_TMA_Bad_Speculation(%)": "Bad Speculation",
            "metric_TMA_..Memory_Bound(%)": "Backend.memory Bound",
            "metric_TMA_..Core_Bound(%)": "Backend.core Bound",
            "metric_TMA_Retiring(%)": "Retiring",
        },
        "backend": {
            "metric_TMA_..Memory_Bound(%)": "Memory Bound",
            "metric_TMA_..Core_Bound(%)": "Core Bound",
        },
        "memory": {
            "metric_TMA_....L1_Bound(%)": "L1 Bound",
            "metric_TMA_....L2_Bound(%)": "L2 Bound",
            "metric_TMA_....L3_Bound(%)": "L3 Bound",
            "metric_TMA_....DRAM_Bound(%)": "DRAM Bound",
        },
        "ports": {
            "metric_TMA_....Ports_Utilization(%)": "All",
            "metric_TMA_....Divider(%)": "Devider",
            "metric_TMA_......Ports_Utilized_0(%)": "Port 0",
            "metric_TMA_......Ports_Utilized_1(%)": "Port 1",
            "metric_TMA_......Ports_Utilized_2(%)": "Port 2",
            "metric_TMA_......Ports_Utilized_3m(%)": "Port 3m",
        },
    }


class TopDownSPRPloter(BaseTopDownPloter):
    cate_map = {
        "top": {
            "metric_TMA_Frontend_Bound(%)": "Frontend Bound",
            "metric_TMA_..Memory_Bound(%)": "Backend.memory Bound",
            "metric_TMA_..Core_Bound(%)": "Backend.core Bound",
            "metric_TMA_Bad_Speculation(%)": "Bad Speculation",
            "metric_TMA_Retiring(%)": "Retiring",
        },
        "backend": {
            "metric_TMA_..Memory_Bound(%)": "Memory Bound",
            "metric_TMA_..Core_Bound(%)": "Core Bound",
        },
        "memory": {
            "metric_TMA_....Store_Bound(%)": "Store Bound",
            "metric_TMA_....L1_Bound(%)": "L1 Bound",
            "metric_TMA_....L2_Bound(%)": "L2 Bound",
            "metric_TMA_....L3_Bound(%)": "L3 Bound",
            "metric_TMA_....L3_Miss_Bound(%)": "L3 Miss Bound",
        },
        "ports": {
            "metric_TMA_....Ports_Utilization(%)": "All",
            "metric_TMA_..........Port_0(%)": "Port 0",
            "metric_TMA_..........Port_1(%)": "Port 1",
            "metric_TMA_..........Port_6(%)": "Port 6",
            "metric_TMA_........Load_Op_Utilization(%)": "Load",
            "metric_TMA_........Store_Op_Utilization(%)": "Store",
            "metric_TMA_....Divider(%)": "Divider",
            "metric_TMA_....AMX_Busy(%)": "AMX",
        },
    }


class TopDownEMRPloter(TopDownSPRPloter):
    pass


class TopDownGNRPloter(TopDownSPRPloter):
    pass

# class TopDownSRFPloter(BaseTopDownPloter):
#     cate_map = {
#          "top": {
#             "metric_TMA_Frontend_Bound(%)": "Frontend Bound",
#             "metric_TMA_..Memory_Bound(%)": "Backend.memory Bound",
#             "metric_TMA_..Core_Bound(%)": "Backend.core Bound",
#             "metric_TMA_Bad_Speculation(%)": "Bad Speculation",
#             "metric_TMA_Retiring(%)": "Retiring",
#         },
#         "backend": {
#             "metric_TMA_..Memory_Bound(%)": "Memory Bound",
#             "metric_TMA_..Core_Bound(%)": "Core Bound",
#         },
#         "memory": {
#             "metric_TMA_....Store_Bound(%)" : "Store Bound",
#             "metric_TMA_....L1_Bound(%)": "L1 Bound",
#             "metric_TMA_....L2_Bound(%)": "L2 Bound",
#             "metric_TMA_....L3_Bound(%)": "L3 Bound",
#             "metric_TMA_....L3_Miss_Bound(%)": "DRAM Bound",
#         },
#         "ports": {
#             "metric_TMA_....Ports_Utilization(%)": "Port util",
#             "metric_TMA_....Divider(%)": "Devider",
#             "metric_TMA_....Serializing_Operation(%)": "Serializing",
#             "metric_TMA_....AMX_Busy(%)": "AMX busy",
#             "metric_TMA_..........Port_0(%)" : "Port 0",
#             "metric_TMA_..........Port_1(%)" : "Port 1",
#             "metric_TMA_..........Port_6(%)" : "Port 6",
#         },
#         
#     }

class TopDownCWFPloter(BaseTopDownPloter):
    cate_map = {
         "top": {
            "metric_TMA_Frontend_Bound(%)": "Frontend Bound",
            "metric_TMA_..Memory_Bound(%)": "Backend.memory Bound",
            "metric_TMA_..Core_Bound(%)": "Backend.core Bound",
            "metric_TMA_Bad_Speculation(%)": "Bad Speculation",
            "metric_TMA_Retiring(%)": "Retiring",
        },
        "backend": {
            "metric_TMA_..Memory_Bound(%)": "Memory Bound",
            "metric_TMA_..Core_Bound(%)": "Core Bound",
        },
        "memory": {
            "metric_TMA_....Store_Bound(%)" : "Store Bound",
            "metric_TMA_....L1_Bound(%)": "L1 Bound",
            "metric_TMA_....L2_Bound(%)": "L2 Bound",
            "metric_TMA_....L3_Bound(%)": "L3 Bound",
            "metric_TMA_....L3_Miss_Bound(%)": "DRAM Bound",
        },
        "ports": {
            "metric_TMA_....Ports_Utilization(%)": "Port util",
            "metric_TMA_....Divider(%)": "Devider",
            "metric_TMA_....Serializing_Operation(%)": "Serializing",
            "metric_TMA_....AMX_Busy(%)": "AMX busy",
            "metric_TMA_..........Port_0(%)" : "Port 0",
            "metric_TMA_..........Port_1(%)" : "Port 1",
            "metric_TMA_..........Port_6(%)" : "Port 6",
        },
        
    }

class TopDownDMRPloter(BaseTopDownPloter):
    cate_map = {
        "top": {
            "metric_TMAM_Frontend_Bound(%)": "Frontend Bound",
            "metric_TMAM_..Memory_Bound(%)": "Backend.memory Bound",
            "metric_TMAM_..Core_Bound(%)": "Backend.core Bound",
            "metric_TMAM_Bad_Speculation(%)": "Bad Speculation",
            "metric_TMAM_Retiring(%)": "Retiring",
        },
        "backend": {
            "metric_TMAM_..Memory_Bound(%)": "Memory Bound",
            "metric_TMAM_..Core_Bound(%)": "Core Bound",
        },
        "memory": {
            "metric_TMAM_....L1_Bound(%)": "L1 Bound",
            "metric_TMAM_....L2_Bound(%)": "L2 Bound",
            "metric_TMAM_....L3_Bound(%)": "L3 Bound",
            "metric_TMAM_....MEM_Bound(%)": "DRAM Bound",
        },
        "ports": {
            "metric_TMAM_....Ports_Utilization(%)": "All",
            "metric_TMAM_....Divider(%)": "Devider",
            "metric_TMAM_......0_Ports_Utilized(%)": "Port 0",
            "metric_TMAM_......1_Port_Utilized(%)": "Port 1",
            "metric_TMAM_......2_Ports_Utilized(%)": "Port 2",
            "metric_TMAM_......3m_Ports_Utilized(%)": "Port 3m",
        },
    }
