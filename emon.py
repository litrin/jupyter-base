import os
from pathlib import Path

import pandas


class EMONDataBase:
    """Shared filtering and data-access interface for EMON readers."""

    @property
    def system_summary(self):
        return self.read_summary("system")

    @property
    def socket_summary(self):
        return self.read_summary("socket")
    
    @property
    def core_summary(self):
        return self.read_summary("core")

    @property
    def thread_summary(self):
        return self.read_summary("thread")
    
    def uncore_summary(self, uncore):
        return self.read_summary("%s uncore" % uncore)
    
    def socket_detail(self, socket=None):
        df = self.read_detail("socket")
        if socket is None:
            return df

        return df[df["socket"] == socket]
    
    def core_detail(self, socket=None, core=None):
        df = self.read_detail("core")
        if socket is None:
            return df

        df = df[df["socket"] == socket]
        if core is None:
            return df

        return df[df["core"] == core]

    def thread_detail(self, socket=None, core=None, thread=None):
        df = self.read_detail("thread")
        if socket is None:
            return df

        df = df[df["socket"] == socket]
        if core is None:
            return df
            
        df[df["core"] == core]
        if thread is None:
            return df

        return df[df["thread"] == thread]
        
    
    def uncore_detail(self, uncore, socket=None, unit=None):
        df = self.read_uncore_detail(uncore)
        if socket is None:
            return df

        df = df[df["socket"] == socket]
        if unit is None:
            return df

        return df[df["unit"] == unit]


class EMONExcelReader(EMONDataBase):
    def __init__(self, filename):
        self.filename = os.fspath(filename)
        
    def read_summary(self, view):
        sheet_name = "%s view" % view.lower()
        return pandas.read_excel(self.filename, sheet_name=sheet_name, index_col=0)
    
    def read_detail(self, view):
        sheet_name = "details %s view" % view.lower()
        df = pandas.read_excel(self.filename, sheet_name=sheet_name)
        df = df.set_index("#sample", drop=True)
        return df
    
    def read_uncore_detail(self, uncore):
        sheet_name = "%s details uncore view" % uncore.lower()
        df = pandas.read_excel(self.filename, sheet_name=sheet_name)
        df = df.set_index("#sample", drop=True)
        return df
    

class EMONCSVReader(EMONDataBase):
    def __init__(self, path):
        self.path = os.fspath(path)
        
    def read_summary(self, view):
        view = view.lower().strip()
        if view.endswith(" uncore"):
            uncore = view[:-7].strip()
            filename = "__mpp_%s_uncore_view_summary.csv" % uncore
        else:
            filename = "__mpp_%s_view_summary.csv" % view
        filename = os.path.join(self.path, filename)
        return pandas.read_csv(filename, index_col=0)
    
    def read_detail(self, view):
        filename = "__mpp_%s_view_details.csv" % view
        filename = os.path.join(self.path, filename)
        df = pandas.read_csv(filename)
        df = df.set_index("#sample", drop=True)
        return df
    
    def read_uncore_detail(self, uncore):
        filename = "__mpp_%s_uncore_view_details.csv" % uncore.lower()
        filename = os.path.join(self.path, filename)
        df = pandas.read_csv(filename)
        df = df.set_index("#sample", drop=True)
        return df
    

class EMON:
    def __new__(cls, path):
        path_str = os.fspath(path)
        suffix = Path(path_str).suffix.lower()
        if suffix in {".xls", ".xlsx"}:
            return EMONExcelReader(path_str)
        return EMONCSVReader(path_str)



class EMONCollection:

    def __init__(self, path_list):
        self.emon_data = [ EMON(i) for i in path_list]
    
    def get_combine(self, view, col):
        view = "%s_summary" % view
        return pandas.DataFrame({ 
            i.path : getattr(i, view)[col] for i in self.emon_data
        })

    def socket_view(self, skt_str):
        return self.get_combine("socket", skt_str)

    def core_view(self, core_str):
        return self.get_combine("core", core_str)

    def list_sockets(self):
        tmp = {}
        for skt in self.emon_data[0].socket_summary.columns:
            tmp[skt] = self.socket_view(skt)

        return tmp

    def list_cores(self, col=None):
        tmp = {}
        if col is None:
            col = self.emon_data[0].core_summary.columns[:8]
            
        for core in col:
            tmp[core] = self.core_view(core)

        return tmp


    def to_excel(self, filename, views=[("socket", "socket 0"), ("core", "socket 0 core 0")]):
        """Export frozen, auto-sized sheets with percentage comparison heatmaps."""
        with pandas.ExcelWriter(filename, engine="xlsxwriter") as writer:
            percentage_format = writer.book.add_format({"num_format": "0.00%"})
            for view, col in views:
                col_name = "%s - %s" % (view.upper(), col)
                emon_data = self.get_combine(view, col)
                
                comparison = emon_data.apply(min, axis=1) / emon_data.apply(max, axis=1)
                emon_data[""] = None
                emon_data["min/max"] = comparison
                emon_data[emon_data["min/max"] < 0] = 0 # fix negative numbers
                
                emon_data.to_excel(writer, sheet_name=col_name, freeze_panes=(1,1))
                worksheet = writer.sheets[col_name]
                comparison_column = len(emon_data.columns)
                worksheet.set_column(comparison_column, comparison_column, None, percentage_format)
                if not emon_data.empty:
                    worksheet.conditional_format(1, comparison_column, len(emon_data), comparison_column, {
                        "type": "3_color_scale",
                        "min_type": "num",
                        "min_value": 0,
                        "min_color": "#F8696B",
                        "mid_type": "num",
                        "mid_value": 0.5,
                        "mid_color": "#FFEB84",
                        "max_type": "num",
                        "max_value": 1,
                        "max_color": "#63BE7B",
                    })
                worksheet.autofit()



    
