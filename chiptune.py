# Compatibility with songs and scripts written for SCEP 1.0 and 1.1.
# New code should import chiptune_engine instead.
import sys
import chiptune_engine

sys.modules[__name__] = chiptune_engine
