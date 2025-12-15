import os
import warnings
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.proj3d import proj_transform
from mpl_toolkits.mplot3d.axes3d import Axes3D
from matplotlib.patches import FancyArrowPatch
from matplotlib import cm


class Arrow3D(FancyArrowPatch):
    def __init__(self, x, y, z, dx, dy, dz, *args, **kwargs):
        super().__init__((0, 0), (0, 0), *args, **kwargs)
        self._xyz = (x, y, z)
        self._dxdydz = (dx, dy, dz)

    def draw(self, renderer):
        x1, y1, z1 = self._xyz
        dx, dy, dz = self._dxdydz
        x2, y2, z2 = (x1 + dx, y1 + dy, z1 + dz)

        xs, ys, zs = proj_transform((x1, x2), (y1, y2), (z1, z2), self.axes.M)
        self.set_positions((xs[0], ys[0]), (xs[1], ys[1]))
        super().draw(renderer)

    def do_3d_projection(self, renderer=None):
        x1, y1, z1 = self._xyz
        dx, dy, dz = self._dxdydz
        x2, y2, z2 = (x1 + dx, y1 + dy, z1 + dz)

        xs, ys, zs = proj_transform((x1, x2), (y1, y2), (z1, z2), self.axes.M)
        self.set_positions((xs[0], ys[0]), (xs[1], ys[1]))

        return np.min(zs)


def _arrow3D(ax, x, y, z, dx, dy, dz, *args, **kwargs):
    """Add an 3d arrow to an `Axes3D` instance."""

    arrow = Arrow3D(x, y, z, dx, dy, dz, *args, **kwargs)
    ax.add_artist(arrow)


setattr(Axes3D, "arrow3D", _arrow3D)


def plotSimpleGeometry(buildingparameters, channelparameters):
    channels = channelparameters["channels"]
    totalstorey = channelparameters["totalstorey"]
    basementstorey = channelparameters["basementstorey"]
    ugstorey = totalstorey - (basementstorey + 1)
    heightstorey = channelparameters["heightstorey"]
    block = buildingparameters["building"]["block"][channelparameters["blockno"]]
    width = channelparameters["width"]  # hor_scale
    length = channelparameters["length"]  # hor_scale
    # hor_lim = 0.5
    base_x = np.array(
        [width * 0.5, -width * 0.5, -width * 0.5, width * 0.5, width * 0.5]
    )
    base_y = np.array(
        [length * 0.5, length * 0.5, -length * 0.5, -length * 0.5, length * 0.5]
    )

    bname = buildingparameters["building"]["buildingname"]
    blat = buildingparameters["building"]["latitude"]
    blon = buildingparameters["building"]["longitude"]

    buildinginfo = "\n".join(
        (
            f"{bname}",
            f"Blok: {block}",
            f"Toplam Kat Sayısı: {totalstorey}",
            f"Bodrum Kat Sayısı: {basementstorey}",
            # f"Enlem: {blat}",
            # f"Boylam: {blon}"
        )
    )

    # Figure
    plt.rcParams["grid.color"] = (0.5, 0.5, 0.5, 0.25)
    fig = plt.figure(figsize=(8, 8))
    # ax = plt.axes(projection ="3d")
    ax = fig.add_subplot(111, projection="3d")

    # Fixing random state for reproducibility
    np.random.seed(19680801)

    # Base Nodes
    depthbasement = -basementstorey * heightstorey
    # ax.scatter(base_x, base_y, zs= depthbasement, s=5, color="black", label="Base Nodes")

    # Base Elements
    # ax.plot(base_x, base_y, zs= depthbasement, lw=1, color="black", alpha=0.75, label="Base Elements")

    # Base Surface
    sur_x = [-width * 0.5, width * 0.5]
    sur_y = [-length * 0.5, length * 0.5]
    sur_x, sur_y = np.meshgrid(sur_x, sur_y)
    # ax.plot_surface(sur_x, sur_y, np.zeros((2,2)), color="blue",
    #                alpha=0.08, linewidth=0.2, antialiased=False)

    for stry in range(totalstorey):
        # Storey Nodes
        ax.scatter(
            base_x,
            base_y,
            zs=depthbasement + (stry + 1) * heightstorey,
            s=3,
            color="black",
            alpha=0.75,
            label="Storey Nodes",
        )

        # Storey Elements
        ax.plot(
            base_x,
            base_y,
            zs=depthbasement + (stry + 1) * heightstorey,
            lw=0.75,
            color="black",
            alpha=0.35,
            label="Storey Elements",
        )

        # Storey Surface
        # ax.plot_surface(sur_x, sur_y, np.ones((2,2))*(depthbasement+(stry+1)*heightstorey), color="blue",
        #            alpha=0.1, linewidth=0, antialiased=True)

        if stry > 0:
            # Column Elements
            ax.plot(
                [width * 0.5, width * 0.5],
                [length * 0.5, length * 0.5],
                zs=[
                    depthbasement + (stry) * heightstorey,
                    depthbasement + (stry + 1) * heightstorey,
                ],
                lw=0.75,
                color="black",
                alpha=0.25,
                label="Column Elements",
            )
            ax.plot(
                [-width * 0.5, -width * 0.5],
                [length * 0.5, length * 0.5],
                zs=[
                    depthbasement + (stry) * heightstorey,
                    depthbasement + (stry + 1) * heightstorey,
                ],
                lw=0.75,
                color="black",
                alpha=0.25,
                label="Column Elements",
            )
            ax.plot(
                [-width * 0.5, -width * 0.5],
                [-length * 0.5, -length * 0.5],
                zs=[
                    depthbasement + (stry) * heightstorey,
                    depthbasement + (stry + 1) * heightstorey,
                ],
                lw=0.75,
                color="black",
                alpha=0.25,
                label="Column Elements",
            )
            ax.plot(
                [width * 0.5, width * 0.5],
                [-length * 0.5, -length * 0.5],
                zs=[
                    depthbasement + (stry) * heightstorey,
                    depthbasement + (stry + 1) * heightstorey,
                ],
                lw=0.75,
                color="black",
                alpha=0.25,
                label="Column Elements",
            )

    props = dict(boxstyle="round", facecolor="wheat", alpha=0.3)

    # Channels
    for cha in channels:
        arr_x = cha["location"][0] * width * 0.5
        arr_y = cha["location"][1] * length * 0.5
        if cha["direction"] == "X":
            arre_x = arr_x + width / 3
            arre_y = arr_y

            # Channel Arrow
            ax.arrow3D(
                arr_x,
                arr_y,
                ((cha["storey"] + 1) * heightstorey),
                arre_x - arr_x,
                arre_y - arr_y,
                0,
                mutation_scale=2,
                color="red",
            )

            # Channel Text
            ax.text(
                arre_x,
                arre_y,
                (cha["storey"] + 1) * heightstorey,
                str(cha["channelname"]),
                cha["direction"].lower(),
                bbox=props,
                fontsize=5.5,
                verticalalignment="top",
            )

            # Storey Surface
            ax.plot_surface(
                sur_x,
                sur_y,
                np.ones((2, 2)) * ((cha["storey"] + 1) * heightstorey),
                color="blue",
                alpha=0.3,
                linewidth=0.5,
                antialiased=True,
            )

        elif cha["direction"] == "Y":
            arre_x = arr_x
            arre_y = arr_y + length / 3

            # Channel Arrow
            ax.arrow3D(
                arr_x,
                arr_y,
                (cha["storey"] + 1) * heightstorey,
                arre_x - arr_x,
                arre_y - arr_y,
                0,
                mutation_scale=2,
                color="red",
            )

            # Channel Text
            ax.text(
                arre_x,
                arre_y,
                (cha["storey"] + 1) * heightstorey,
                str(cha["channelname"]),
                cha["direction"].lower(),
                bbox=props,
                fontsize=5.5,
                verticalalignment="top",
            )

        elif cha["direction"] == "Z":
            arre_x = arr_x
            arre_y = arr_y

            # Channel Arrow
            ax.arrow3D(
                arr_x,
                arr_y,
                (cha["storey"] + 1) * heightstorey,
                arre_x - arr_x,
                arre_y - arr_y,
                length / 3,
                mutation_scale=2,
                color="red",
            )

            # Channel Text
            ax.text(
                arre_x,
                arre_y,
                (cha["storey"] + 1) * heightstorey,
                str(cha["channelname"]),
                "x",
                bbox=props,
                fontsize=5.5,
                verticalalignment="bottom",
            )

    # Info text place a text box in upper left in axes coords
    ax.text(
        totalstorey * heightstorey * 0.5,
        totalstorey * heightstorey * 0.5,
        totalstorey * heightstorey * 0.5,
        buildinginfo,
        transform=ax.transAxes,
        fontsize=9,
        verticalalignment="bottom",
        bbox=props,
    )

    # Make legend, set axes limits and labels
    ax.set_xlim(-width * 0.5 - 5, width * 0.5 + 5)
    ax.set_ylim(-length * 0.5 - 5, length * 0.5 + 5)

    ax.set_xlim(-totalstorey * heightstorey * 0.5, totalstorey * heightstorey * 0.5)
    ax.set_ylim(-totalstorey * heightstorey * 0.5, totalstorey * heightstorey * 0.5)
    ax.set_zlim(
        -basementstorey * heightstorey,
        max(buildingparameters["building"]["totalstorey"]) * heightstorey,
    )

    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z (m)")

    # Grid info
    ax.xaxis._axinfo["grid"]["linestyle"] = ":"
    ax.yaxis._axinfo["grid"]["linestyle"] = ":"
    ax.zaxis._axinfo["grid"]["linestyle"] = ":"

    # ax.legend()

    # Figure Layout
    fig.tight_layout()
    fig.subplots_adjust(left=-0.08)  # plot outside the normal area

    # Makes Z axis label ticks integer
    from matplotlib.ticker import MaxNLocator

    ax.zaxis.set_major_locator(MaxNLocator(integer=True))

    # Customize the view angle
    # ax.view_init(elev=20., azim=-35, roll=0)
    ax.view_init(elev=14, azim=-35)

    ax.xaxis.set_ticklabels([])
    ax.yaxis.set_ticklabels([])

    plt.savefig(f"outputs/geometry/simplegeometry_{block}.png", dpi=300)
    plt.close(fig)
