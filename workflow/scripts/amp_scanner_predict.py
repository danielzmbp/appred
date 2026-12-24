#!/usr/bin/env python
# -*- coding: UTF-8
'''
amp_scanner_predict.py
By: Dan Veltri (dan.veltri@gmail.com)
Last Updated 5.14.2018

Description: Makes AMP predictions given a FASTA file and trained Keras .h5 model as input.

Usage: python amp_scanner_predict.py <input_fasta> <input_model> <output_csv>

Proteins in <input_fasta> must be 20 classic AAs or X (treated as a padding character).
Keras and TensorFlow version of <input_model> HDF5 model should be same as the current system.

Output:	Saves to the current working directory -
		<input>_AMPCandidates.fa - FASTA file of peptides predicted as AMPs
		<input>_Prediction_Summary.csv - CSV file of prediction results

Citation: D. Veltri, U. Kamath and A. Shehu (2018) Bioinformatics, 34(16):2740–2747.
'''

from __future__ import print_function # enable python3 printing
from time import gmtime, strftime
print("STARTING JOB: " + strftime("%Y-%m-%d %H:%M:%S", gmtime()))

import sys
import os
os.environ['TF_CPP_MIN_LOG_LEVEL']='2' # turns off tensorflow SSE compile warnings
os.environ['TF_USE_LEGACY_KERAS']='1'

from Bio import SeqIO
# The published model was saved with Keras 2 and cannot be read by Keras 3,
# so it is loaded through tf_keras, the Keras 2 compatibility package.
from tf_keras.models import load_model
from tf_keras.preprocessing import sequence

if len(sys.argv) < 3:
    sys.exit("Usage: python amp_scanner_predict.py <input_fasta> <input_model> [output_csv]")

fname = sys.argv[1] # Input FASTA file of peptides
model = sys.argv[2] # Saved Keras model in HDF5 format'
basefile = os.path.basename(fname)
basename = os.path.splitext(basefile)[0]
outfile = sys.argv[3] if len(sys.argv) > 3 else os.path.join("results", basename + "_amp.csv")
thrsh = 0.5 # greater than this value = AMP

if not os.path.isfile(model):
    sys.exit("Model file '" + model + "' not found. Download 020419_FULL_MODEL.h5 "
             "from https://github.com/dan-veltri/amp-scanner-v2 (trained-models folder).")

# LOAD SEQUENCES
amino_acids = "XACDEFGHIKLMNPQRSTVWY"
aa2int = dict((c, i) for i, c in enumerate(amino_acids))
X_test = []
warn = []
ids = []
seqs = []
max_length = 200

print("Encoding sequences...")
for s in SeqIO.parse(fname,"fasta"):
    if(len(str(s.seq))<10 or len(str(s.seq))>200):
        warn.append('*')
    else:
        warn.append('')
    ids.append(str(s.id))
    seqs.append(str(s.seq))
    X_test.append([aa2int[aa] for aa in str(s.seq).upper()])

X_test = sequence.pad_sequences(X_test, maxlen=max_length)

# LOAD MODEL
print("Loading model and weights for file: " + model)
loaded_model = load_model(model, compile=False)

# PREDICT AND SAVE
print("Making predictions and saving results...")
fpsum = open(outfile, 'w')
fpsum.write("SeqID,Prediction_Class,Prediction_Probability,Sequence\n")

preds = loaded_model.predict(X_test)

for i, pred in enumerate(preds):
    label = "AMP" if pred[0] > thrsh else "Non-AMP"
    fpsum.write("{},{}{},{},{}\n".format(ids[i],label,warn[i],round(float(pred[0]),4),seqs[i]))

fpsum.close()

print("Saved file: " + outfile)
print("JOB FINISHED: " + strftime("%Y-%m-%d %H:%M:%S", gmtime()))

# END PROGRAM
