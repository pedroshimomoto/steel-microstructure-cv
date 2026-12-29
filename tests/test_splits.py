import pytest

from data_loader import (
    RAW_DIR,
    build_dataframe,
    filter_dataset,
    make_cross_microscope_splits,
    make_splits,
)

# Skip the tests when the dataset has not been downloaded (fresh clone, CI).
needs_data = pytest.mark.skipif(not RAW_DIR.exists(), reason="dataset not downloaded")


@pytest.fixture(scope="module")
def df():
    return build_dataframe()


@needs_data
def test_todas_as_imagens_carregadas(df):
    assert len(df) == 5327
    assert df["label"].notna().all()


@needs_data
@pytest.mark.parametrize("seed", [0, 42, 123])
def test_sem_vazamento_de_amostra_nem_regiao(df, seed):
    sub = filter_dataset(df, microscope_id=0, magnification="20x")
    train, val, test = make_splits(sub, seed=seed)
    for col in ["SampleIDHarm", "region_id"]:
        a, b, c = (set(p[col]) for p in (train, val, test))
        assert not (a & b or a & c or b & c), f"vazamento em {col} com seed={seed}"


@needs_data
def test_test_cross_usa_amostras_do_test(df):
    s = make_cross_microscope_splits(df, train_microscope=0, test_microscope=2, magnification="20x")
    assert len(s["test_cross"]) > 0
    assert set(s["test_cross"]["SampleIDHarm"]) <= set(s["test"]["SampleIDHarm"])
    assert (s["test_cross"]["MicroscopeID"] == 2).all()


@needs_data
def test_split_e_deterministico(df):
    sub = filter_dataset(df, microscope_id=0, magnification="20x")
    a, b = make_splits(sub, seed=42), make_splits(sub, seed=42)
    for x, y in zip(a, b):
        assert x["FileNameHarm"].tolist() == y["FileNameHarm"].tolist()
