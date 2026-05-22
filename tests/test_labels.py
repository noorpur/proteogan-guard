from proteogan_guard.features import seq_features
from proteogan_guard.labels import derive_labels
def test_length_caution():
    cfg={'features':{'max_reasonable_length':1200,'min_reasonable_length':40,'hydrophobic_fraction_caution':0.45,'charged_fraction_caution':0.35,'net_charge_abs_caution':45,'low_complexity_fraction_caution':0.20,'cysteine_fraction_caution':0.08,'homopolymer_run_caution':6,'glyco_motif_caution':8,'instability_proxy_caution':0.42}}
    labels=derive_labels(seq_features('ACDEFGHIK'),cfg); assert labels['label_length_caution']==1; assert labels['label_developability_caution']==1
