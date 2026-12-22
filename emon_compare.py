import matplotlib.pyplot as plt

__all__  = ["EMONCompare"]

class EMONCompare:
    @staticmethod
    def summary(view, data, metric, method=lambda x: x):
        l = len(data.keys())
        fig, axs = plt.subplots(l,1, figsize=(8, 3*l), layout='constrained')
        i = 0
        for tag, data_file in data.items():
            tmp = EMON(data_file).read_summary(view.lower())
            tmp = method(tmp.T[metric])
            tmp.plot(ax=axs[i], grid=True, title = "%s - (%s)" % (metric,tag))

            i+=1 
            
    @staticmethod
    def detail(view, data, metric, method=lambda x: x[x["socket"] == 0]):
        l = len(data.keys())
        fig, axs = plt.subplots(l, 1, figsize=(8, 3*l), layout='constrained')
        i = 0
        for tag, data_file in data.items():
            tmp = method(EMON(data_file).read_detail(view.lower()))
            tmp = tmp[metric].dropna()
            tmp.plot(ax=axs[i], grid=True, title = "%s - (%s)" % (metric,tag))

            i+=1 