"""Chunk a result to permit byte-for-byte verification from a public workflow log."""
import base64, hashlib, pathlib, sys
data=pathlib.Path(sys.argv[1]).read_bytes()
print("RESULT_HASH",hashlib.sha256(data).hexdigest(),"BYTES",len(data))
for start in range(0,len(data),1800):
    print("RESULT_CHUNK",start,base64.b64encode(data[start:start+1800]).decode("ascii"))
