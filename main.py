# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "connectorx==0.4.5",
#     "geopandas==1.1.4",
#     "marimo>=0.23.13",
#     "openlayers==0.1.6",
#     "polars==1.42.1",
#     "pyarrow==25.0.0",
# ]
# ///

import marimo

__generated_with = "0.23.13"
app = marimo.App(width="full")


@app.cell
def _():
    import marimo as mo
    import openlayers as ol
    from openlayers.geopandas import GeoDataFrame
    import geopandas as gp
    import polars as pl

    C_ = pl.col
    return C_, GeoDataFrame, gp, mo, ol, pl


@app.cell
def _(pl):
    master_locs = pl.read_parquet("https://github.com/darrickyee/Location-Data-Playground/raw/refs/heads/main/master_locs.parquet")
    return (master_locs,)


@app.cell
def _(C_, master_locs, mo, pl):
    _loc_categories = (
        master_locs.select(C_("loc_category")).unique().sort(pl.all())
    )
    dd_loc_category = mo.ui.dropdown(_loc_categories.to_series(), label="Location Category: ", full_width=True)
    return (dd_loc_category,)


@app.cell
def _(C_, dd_loc_category):
    filter_loc_category = C_("loc_category") == (
        dd_loc_category.value or C_("loc_category")
    )
    return (filter_loc_category,)


@app.cell
def _(C_, filter_loc_category, master_locs, mo, pl):
    _loc_types = (
        master_locs.filter(filter_loc_category)
        .select(C_("loc_type"))
        .unique()
        .sort(pl.all())
    )
    dd_loc_type = mo.ui.dropdown(
        _loc_types.to_series(), label="Location Type: ", full_width=True
    )
    return (dd_loc_type,)


@app.cell
def _(C_, dd_loc_type):
    filter_loc_type = C_("loc_type") == (dd_loc_type.value or C_("loc_type"))
    return (filter_loc_type,)


@app.cell
def _(C_, filter_loc_category, filter_loc_type, master_locs, mo, pl):
    _parent_loc_ids = (
        master_locs.filter(filter_loc_type, filter_loc_category)
        .select(C_("parent_loc_id"))
        .unique()
        .sort(pl.all())
    )
    _names_df = (
        master_locs.filter(filter_loc_type, filter_loc_category)
        .select(C_("parent_loc_id").alias("loc_id"))
        .unique()
        .filter(C_("loc_id").is_not_null())
        .join(master_locs.select(C_("loc_id", "loc_name")), on="loc_id")
        .sort("loc_name")
    )
    _options = dict(
        zip(
            _names_df.select(
                C_("loc_name") + " (" + C_("loc_id") + ")"
            ).to_series(),
            _names_df["loc_id"],
        )
    )
    dd_parent_loc_id = mo.ui.dropdown(
        _options, label="Parent Location: ", full_width=True
    )
    return (dd_parent_loc_id,)


@app.cell
def _(C_, dd_parent_loc_id):
    filter_parent_loc_id = (
        True
        if dd_parent_loc_id.value is None
        else C_("parent_loc_id") == dd_parent_loc_id.value
    )
    return (filter_parent_loc_id,)


@app.cell
def _(dd_loc_category, dd_loc_type, dd_parent_loc_id, mo):
    mo.hstack(
        [
            mo.md("### Location filters:"),
            dd_loc_category,
            dd_loc_type,
            dd_parent_loc_id,
        ],
        # align="stretch",
        # justify="space-around",
        widths="equal",
        gap=1,
    )
    return


@app.cell
def _(
    dd_loc_category,
    dd_loc_type,
    dd_parent_loc_id,
    filter_loc_category,
    filter_loc_type,
    filter_parent_loc_id,
    master_locs,
    pl,
):
    loc_table = master_locs.sort(pl.all())
    if any([dd_loc_category.value, dd_loc_type.value, dd_parent_loc_id.value]):
        loc_table = master_locs.filter(
            filter_loc_category, filter_loc_type, filter_parent_loc_id
        ).sort(pl.all())
    return (loc_table,)


@app.cell
def _(GeoDataFrame, gp, loc_table, ol, pl):
    g1 = GeoDataFrame(
        loc_table.select(pl.exclude("latitude", "longitude")).to_pandas(),
        geometry=gp.points_from_xy(
            loc_table["longitude"], loc_table["latitude"]
        ),
        crs="WGS84",
    )
    g1_layer = ol.geopandas.OLAccessor(g1).to_layer()
    return (g1_layer,)


@app.cell
def _(g1_layer, mo, ol):
    init_view = {
        "center": [-71.08306093855496, 42.35736436409823],
        "projection": "EPSG:3857",
        "zoom": 11.259259239636329,
        "extent": [-72.16572141621598, 42, -70.00040046089395, 43],
    }
    m1 = ol.MapWidget(layers=[ol.basemaps.CartoBasemapLayer(ol.basemaps.Carto.VOYAGER), g1_layer])
    m1.add_click_interaction()
    m1.add_tooltip()
    m1.set_view(ol.View(**init_view))
    widget = mo.ui.anywidget(m1)
    return (widget,)


@app.cell
def _(widget):
    widget
    return


@app.cell
def _(loc_table):
    loc_table
    return


if __name__ == "__main__":
    app.run()
