from proteogan_guard.features import seq_features
def test_seq_features_basic():
    f=seq_features('ACDEFGHIKLMNPQRSTVWY'); assert f['length']==20; assert abs(f['canonical_fraction']-1.0)<1e-9; assert f['noncanonical_count']==0
def test_glyco_motif():
    assert seq_features('ANSTA')['glyco_motif_count']>=1
