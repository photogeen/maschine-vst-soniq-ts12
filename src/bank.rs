const N:usize=16;static SPECS:[Spec;N]=[
Spec{key:"bank",name:"BANK",lo:0.,hi:2049.,options:&[]},
Spec{key:"preset",name:"PRESET",lo:0.,hi:99.,options:&[]},
Spec{key:"master",name:"LEVEL dB",lo:-24.,hi:6.,options:&[]},
Spec{key:"random",name:"RANDOM",lo:0.,hi:1.,options:&["Off", "Roll"]},
Spec{key:"pitch",name:"BEND",lo:-8192.,hi:8191.,options:&[]},
Spec{key:"mod",name:"MOD",lo:0.,hi:127.,options:&[]},
Spec{key:"pressure",name:"PRESSURE",lo:0.,hi:127.,options:&[]},
Spec{key:"pedal",name:"DAMPER",lo:0.,hi:1.,options:&["Off", "On"]},
Spec{key:"shift",name:"TRANSPOSE",lo:-24.,hi:24.,options:&[]},
Spec{key:"vel",name:"VELOCITY",lo:1.,hi:150.,options:&[]},
Spec{key:"switch1",name:"PATCH 1",lo:0.,hi:1.,options:&["Off", "On"]},
Spec{key:"switch2",name:"PATCH 2",lo:0.,hi:1.,options:&["Off", "On"]},
Spec{key:"hp",name:"LOW CUT",lo:0.,hi:100.,options:&[]},
Spec{key:"lp",name:"HIGH CUT",lo:0.,hi:100.,options:&[]},
Spec{key:"pan",name:"PAN",lo:-100.,hi:100.,options:&[]},
Spec{key:"width",name:"WIDTH",lo:0.,hi:150.,options:&[]},
];
const DEFAULTS:[f64;N]=[0.0, 0.0, 0.6666666666666666, 0.0, 0.5000305194408838, 0.0, 0.0, 0.0, 0.5, 0.6644295302013423, 0.0, 0.0, 0.0, 0.0, 0.5, 0.6666666666666666];
