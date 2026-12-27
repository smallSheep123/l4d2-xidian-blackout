"use strict";
// Original, deterministic meshes. Only a small set of prototypes is uploaded.
// Each prop contributes one transform. No game model or texture is loaded.
const CampusProps=(()=>{
  const TAU=Math.PI*2;
  const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]];
  const mult=(a,n)=>[a[0]*n,a[1]*n,a[2]*n];
  const pol=(a,r,z)=>[r*Math.cos(a),r*Math.sin(a),z];
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const norm=v=>mult(v,1/(Math.hypot(...v)||1));
  const unit=(a,b)=>norm([a[0]-b[0],a[1]-b[1],a[2]-b[2]]);
  const rgb=n=>[(n>>16)/255,((n>>8)&255)/255,(n&255)/255];
  const tint=(c,t)=>mult(Array.isArray(c)?c:rgb(c),t);
  const rand=seed=>()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  const steel=0x49535b,black=0x1b2229,nickel=0xb8c2c2,wood=0xaf7041;
  const surface={leaf:1,glass:2,light:3,bark:4,metal:5,rock:6,chain:7,beacon:8,plate:9,paint:10,fuel:11};

  // [prototype, xmin, ymin, zmin, xmax, ymax, zmax] in the proxy's axes (HU).
  // Local origins need not be centred. propview.instance handles the rotation
  // and base changes for objects with a ceiling or centre attachment.
  const stock={
    // Trees, plantings and hedges. A pine group represents several individual trees.
    cityTree:["tree",-113.5,-131.8,0,125,128.1,495.6],
    pineTree:["pine",-158.4,-158.9,-1.3,152.5,150.7,587.3],
    shadeTree:["tree",-150.4,-183.3,-0.4,164.5,163.8,436.3],
    smallTree:["tree",-154.1,-143.9,-1.6,145.7,183.3,345.1],
    snag:["snag",-76.3,-118.2,0,82.9,68.4,507],
    dryTree:["dryTree",-154.9,-142,-0.8,145.1,142.6,390.3],
    tallPine:["pine",-157.3,-172.7,-1.3,170.6,154.3,587.3],
    poplar:["poplar",-124.7,-145.4,-0.6,122.3,109.8,1119.4],
    giantPine:["pine",-215.2,-200.5,-1.3,211.7,218.2,822.3],
    apple:["tree",-118.3,-87.8,-2,101.1,101.9,166.3],
    urbanTree:["tree",-63.8,-71.9,0,98.8,75.8,289.9],
    streetTree:["tree",-59.3,-71.4,0,95.2,74.4,289.9],
    broadBush:["bush",-96.7,-83.8,-8.4,101.6,81.8,97.2],
    tallBush:["bush",-65.9,-64.7,-10.7,70.4,90.3,108.2],
    lowBush:["bush",-63,-64.7,-7.1,70.3,56.8,78.6],
    shrub:["bush",-35.5,-33.7,-3.6,35.3,33.2,51.45],
    urbanBush:["bush",-52.7,-63.9,-1.5,49.4,67.6,59.86],
    lowHedge:["hedge256",-80.1,-40.1,-1.1,83.6,50.1,81.9],
    longHedge:["hedge256",-157.6,-49.4,-0.9,155.2,37.1,87.3],
    grove:["grove",-160.3,-310.6,-5.1,331,253,702.7],
    copse:["grove",-195.3,-315,-3.5,260.6,294.4,736.3],
    pines:["pines",-432,-551.5,-0.3,453.9,335.1,663.7],
    woodland:["woodland",-504.8,-685.7,-0.3,474.4,392.6,663.7],
    fern:["grass",-34.2,-37.1,-3.06,34.2,53.4,57.09],
    tuft:["grass",-43,-49.2,-1,43.2,51,47.4],
    fallenTree:["fallenTree",-164.7,-33.1,-16.1,147.1,322.7,86],
    flowerTub:["flowerTub",-29.1,-32.1,0,29.4,27.9,55.4],
    potPlant:["plant",-8.1,-7.6,0,12.1,8.3,46.4],
    // Infrastructure. Narrow and wide bays share fixed local Y and ground pivot.
    trackwire512:["trackwire512",-2.3,-256,0.1,2.3,256,128.1],
    trackwire64:["trackwire64",-2.3,-32,0.1,2.3,32,128.1],
    wire256:["wire256",-1.8,-130.2,0,3.6,125.8,128],
    truss320:["truss320",-15.9,-160,-15.88,15.9,160,15.88],
    truss256:["truss256",-15.9,-128.1,-15.88,15.9,128.1,15.88],
    truss128:["truss128",-15.9,-64,-15.88,15.9,64,15.88],
    stands:["stands",-64,-166,-80,64,6,18],
    flood:["flood",-9.5,-9.7,-4.39,0,9.7,5.1],
    lamp:["lamp",-10,-10,0,105.8,10,450],
    unlitLamp:["lamp",-10,-10,0,105.8,10,450],
    shortlamp:["shortlamp",-8.2,-8.2,0,8.2,8.2,163.9],
    rubbleA:["rubble",-18.9,-13.6,-4.38,18.9,13.6,4.38],
    rubbleB:["rubble",-8.7,-8,-3.48,8.2,8,3.33],
    rubbleC:["rubble",-3.9,-3.2,-6.81,4,4.9,6.81],
    news:["news",-13.7,-13.4,-1.69,13.6,13.4,1.9],
    refuseA:["refuse",-16.1,-59.4,-7.12,35.3,56.9,45.83],
    refuseB:["refuse",-16.1,-59.4,-7.12,35.3,56.9,45.83],
    dumpster:["dumpster",-26.4,-39.9,0,26.4,39.9,53.26],
    dumpster2:["dumpster",-26.4,-39.9,0,26.4,39.9,53.26],
    shuttle:["shuttle",-107.8,-36.1,0,107.8,35.9,115.6],
    hydrant:["hydrant",-9.1,-11.9,0,10.4,11.9,41.37],
    hydrantB:["hydrant",-7.9,-7.9,0,11.5,13.5,44],
    carryon:["luggage",-3.7,-17,-0.28,3.7,17,24.08],
    rail:["rail",-63.5,-1.5,0,63.5,1.5,43],
    cable:["cable",-16.8,9.9,-0.03,10,200.1,3.48],
    parkBench:["bench",-38,-16,0,38,15.1,46],
    plazaBench:["plazaBench",-64,-38,0,64,38,32],
    concrete:["concrete",-9.5,-55.9,0,9.5,55.9,48],
    police:["roadblock",-64,-12.5,0,64,12.5,48],
    cone:["cone",-10.8,-10.8,0,10.8,10.8,27.72],
    turnstile:["turnstile",-33.6,-26.2,0,6.6,26.2,44.85],
    buoy:["buoy",-12.2,-6.1,-6.08,12.2,6.1,6.08],
    poolladder:["poolladder",-13.5,-11.5,0,9.5,11.5,77.7],
    sandbag:["sandbag",-17.1,-72.3,-0.14,16.1,75.7,48.18],
    sandbagB:["sandbag",-17.1,-72.3,-0.14,16.1,75.7,48.18],
    trauma:["trauma",-135.12,-194.24,-.09,134.83,194.27,167.41],
    woodstack:["woodstack",-34.52,-32.07,0,36.16,31.68,64.02],
    waterrack:["waterrack",-30.08,-31.2,0,29.14,31.44,51.26],
    // Standalone pallet and drum use independent pivots and rotations.
    singlePallet:["singlePallet",-24.42,-28,0,24.24,28.17,6.55],
    waterDrum:["waterDrum",-14.3,-14.3,.027,14.3,14.3,45],
    trafficDrum:["trafficDrum",-18.5,-18.5,0,18.5,18.6,56.3],
    waterJug:["waterJug",-9,-6,0,11.3,6,15],
    batteryLamp:["batteryLamp",-7.5,-19.4,-.1,11.7,22.3,12.8],
    trussLamp:["trussLamp",-9.3,-7.1,-22.8,6.2,7.1,0],
    siteLamp:["siteLamp",-15.2,-21.1,.4,21.5,22.1,85.6],
    wallLamp:["wallLamp",-4,-5.5,-10,2.5,5.5,10],
    towGenerator:["towGenerator",-54.8,-29.7,0,30.8,29.7,67.4],
    micStand:["micStand",-7.2,-8.2,0,7.2,4.2,57.7],
    wedge:["wedge",-13.1,-16.3,0,9.4,16.3,16.1],
    splitCase:["splitCase",-24,-48.1,0,41.6,44.8,59.7],
    roller32:["roadCase",-16,-16,0,16,16,35],
    roller64:["roadCase",-16,-32,0,16,32,35],
    foldedTable:["foldedTable",-1.1,-43.5,0,1,43.5,36.3],
    serviceFrame:["serviceFrame",-5,-5.1,0,5,61.1,117.1],
    gateFrameA:["checkpoint",-6.8,-6.9,-52.4,2.7,61,57.6],
    gateFrameB:["checkpoint",-2.7,-6.9,-52.4,2.7,61,57.6],
    hoseReel:["hoseReel",-5.1,-26.1,-42.2,5.1,26.1,42.2],
    campLamp:["lantern",-5,-5.2,0,5,5.3,20.7],
    compressor:["compressor",-29.2,-16.4,0,37.9,16.3,46.4],
    coffeeTable:["coffeeTable",-16.2,-32.5,0,16.3,32.5,24.1],
    heavyTable:["trestle",-20.6,-47,-28.9,20.6,47,10.9],
    utilityTable:["folding",-24,-52,0,24,52,36],
    counterStool:["counterStool",-10.8,-10.3,2.2,10.8,10.3,35.9],
    fuseCabinet:["fuseCabinet",-12.9,-15.5,-25.1,12.9,15.5,25.1],
    squashedCan:["squashedCan",-2.2,-2.8,-1.4,2.3,3.1,1.8],
    milkCarton:["milkCarton",-3.4,-3.4,-8.1,3.4,3.4,8.1],
    marketShelf:["merchShelf",-9.2,-36.1,0,13.4,36.1,92.2],
    salesShelf:["merchShelf",-9.2,-36.1,-24,7.9,36.1,24.2],
    newsRack:["newsRack",-11.9,-24.8,0,11.9,24.8,51.1],
    shopCart:["cart",-24.8,-12.8,0,25.3,12.8,47.8],
    cageCart:["cageCart",-15,-61.2,0,15,55,76.2],
    drinkRow:["drinkRow",-1.8,-38.7,0,2.2,38.8,13.7],
    foodChiller:["foodChiller",-20.7,-72.8,.1,26.8,72.8,97.5],
    commercialFridge:["commercialFridge",-24,-33,0,22.7,33,112],
    woodChest:["woodChest",-20.1,-33.9,-20.1,20.3,33.9,20.1],
    largeCrate:["woodChest",-20.1,-20,.1,20.1,19.9,40.1],
    produceBin:["produceBin",-9.1,-13,-7.5,9.1,13,7.5],
    fieldRelay:["fieldRelay",-25,-15,-21,18,12,18],
    generator:["generator",-35.74,-58.61,-.63,40.28,88.22,324.14],
    supplyhumvee:["supplyhumvee",-76.86,-129.13,-1.94,78.07,105.87,124.61],
    cloth256:["cloth256",-3.13,-128,0,1.38,128,136],
    speaker:["speaker",-19,-17,0,19,17,103],
    board1:["board",-43.5,-6.7,-9.4,43.7,2.2,104.5],
    board2:["board",-43.5,-17.4,-9.4,43.7,1.2,104.4],
    board3:["board",-43.5,-16.3,-9.4,43.7,1.3,104.1],
    board4:["board",-43.5,-16.2,-9.4,43.7,1.3,104],
    board5:["board",-43.5,-14.5,-9.4,43.7,1.2,104],
    hatchback:["hatchback",-84.4,-38.8,-0.08,86.9,39.4,59.92],
    car:["car",-110.5,-46.5,-0.1,106.4,46.4,63.8],
    alarmcar:["alarmcar",-110.5,-46.5,-0.1,106.4,46.4,63.8],
    saloon84:["car",-113,-46.2,-0.5,116.4,46.2,62.2],
    wreck:["hatchback",-88.2,-42.9,-3.2,86.9,39.5,61.9],
    wreckSedan:["car",-109.6,-45.9,-4.9,106.2,47.2,62.9],
    ambulance:["ambulance",-175,-88.1,-0.8,115.6,59.9,108.6],
    van:["van",-116.2,-48.9,-0.8,116.3,48.9,89.7],
    bus:["bus",-241.5,-57.4,-0.7,242.8,61,140.3],
    taxi:["car",-111.8,-44.2,-0.2,120.5,44.2,78.7],
    suv:["suv",-120.1,-52.5,-0.8,110.3,53.8,81.1],
    delivery:["delivery",-156.7,-58,0.2,131.8,58,115.6],
    pickup:["pickup",-168.2,-56.7,-0.8,128.9,56,90.6],
    parcel:["parcel",-12.6,-11.7,0.02,12.3,11.8,19.32],
    extinguisher:["extinguisher",0,-5.5,0,8.4,4.8,24.19],
    papers:["papers",-13.8,-12,-0.01,12,13.6,24.63],
    mouse:["mouse",-3.1,-1.4,0,3.2,1.8,1.5],
    lockerBench:["lockerBench",-60.4,-5.6,0.08,59.6,5.7,23.48],
    drawers:["drawers",-13.7,-10.5,0,13.7,10.5,63],
    filebox:["filebox",-13.1,-6.9,0,13.1,6.9,16.39],
    mug:["mug",-2.1,-2.2,0,2.2,3.7,5.27],
    // Interiors. Preserve model family, even when legacy names are ambiguous.
    cafeChair:["chair",-13.4,-12.1,0,13.4,12.1,38.2],
    officeChair:["officeChair",-13.4,-12.7,0,13.2,12.7,41.3],
    foldingChair:["foldingChair",-13.7,-10.9,-0.08,9.8,11,37.22],
    lobby:["lobby",-17.5,-19.7,0.09,17.3,16.8,45.06],
    folding:["folding",-18.2,-43.5,0,18.2,43.5,29.94],
    workdesk:["workdesk",-20.3,-51.8,0,19.3,51.8,31.86],
    monitor:["monitor",-5.5,-11.2,0,5.5,11.2,25.48],
    keyboard:["keyboard",-3.8,-14.8,0.01,3.8,11.3,3.16],
    rowA:["books",0,-8,0,11.1,10.5,13.54],
    rowB:["books",-1.1,-11.7,0,9.4,12,13.52],
    shelf:["shelf",-8.8,-32,0,8.9,32,96],
    clipboard:["clipboard",-7.6,-4.9,0.03,6.4,4.9,1.18],
    desklamp:["desklamp",-7.2,-7.2,0.81,7.2,7.2,26],
    printer:["printer",-14.2,-13.7,-0.01,14.3,13.6,16.22],
    landline:["landline",-5.3,-3.8,0,5.3,3.8,3.76],
    directory:["directory",-6.4,-5.1,0.03,6.6,6,4.3],
    filesA:["filegroup",-13.7,-32,0,13.8,32.1,63],
    filesB:["filegroup",-13.7,-32,0,13.8,32.1,63],
    breaker:["breaker",-6.6,-6.5,0,5.7,6.3,25.78],
    intercom:["intercom",0,-4,-5,2.9,4,5],
    piano:["piano",-24.6,-43.7,-0.1,23.6,43.1,71],
    pianoStool:["pianoStool",-9.7,-20.7,0,9.7,20,18.51],
    fanmotor:["fanmotor",-10.9,-10.9,0,10.9,10.9,32.08],
    fanblade:["fanblade",-4.9,-39.3,0,4.9,39.3,3.35],
    bed:["bed",-23.7,-48.5,0,23.6,48.6,26.6],
    medcart:["medcart",-12,-8.1,0,12.2,8,34.13],
    iv:["iv",-12.4,-12.1,0,11,11.9,61.9],
    armchair:["easy",-22,-22.2,0,24.6,22.2,40.3],
    armchairAlt:["easy",-22,-21.2,0,24.6,21.2,40.3],
    coffee:["ovalCoffee",-14.9,-30,0,15.2,30.1,20.1],
    fridge:["miniFridge",-10.4,-12.6,0,10.4,12.0,34.1],
    microwave:["oven",-15.5,-11.8,0,15.5,11.8,16.5],
    coffeemaker:["drip",-9.6,-5.8,0,7,5.2,18.3],
    sofaLong:["sofa",-20.4,-54.5,0,21.8,54.5,38.67],
    sofaSlim:["sofa",-20.4,-54.1,0,21.7,54.1,38.67],
    sofa:["sofa",-21.6,-52.5,0,21.9,52.5,45.09],
    // Kitchens, washrooms, refuse and travel.
    plate:["plate",-4.2,-4.3,0.02,4.2,4.2,0.45],
    mealbox:["mealbox",-2.8,-4.8,0,2.8,4.8,2.01],
    can:["can",-1.6,-1.3,0,1.6,2,6.12],
    flask:["flask",-7.3,-7.3,0.16,7.3,7.2,25.18],
    bottle:["bottle",-1.8,-1.9,0,1.8,1.9,12.76],
    smallBottle:["bottle",-1.8,-1.9,0,1.8,1.9,12.76],
    tallBottle:["bottle",-4,-4,0,4,4,17],
    plastic1:["plastic",-7,-6,0,7,7,22],
    plasticSmall:["plastic",-5.4,-4.9,0,5.2,5.7,18.56],
    plastic2:["plastic",-4,-6,0,5,6,20],
    plastic3:["plastic",-5,-5,0,5,5,27],
    register:["register",-8.5,-7,0,8.7,7,14.15],
    vent:["vent",0,-31.4,-0.01,33.9,31.4,54.2],
    kitchen:["kitchen",0,-35.9,-0.01,26,37,41.5],
    saucepan:["saucepan",-3.8,-4.9,-2.14,4.4,9.4,4.07],
    stewPot:["stewPot",-6.5,-10.1,-0.86,8.3,9,11.86],
    metalPot:["stewPot",-9.6,-7.5,0,10,7.5,13.56],
    coffeePot:["coffeePot",-3.6,-3.6,0,7,3.6,7.32],
    teapot:["teapot",-3.9,-5,-0.25,3.7,4.4,8.38],
    cooler:["cooler",-9,-7.4,0,9.1,7.4,65.9],
    drinking:["drinking",-0.1,-8,3.88,18.4,8,36.2],
    bigBin:["trash",-15.9,-14.8,-0.13,16.3,14.8,50.36],
    kitchenBin:["trash",-10.4,-10.4,0.02,10.4,10.4,39.28],
    highBin:["trash",-12.4,-12.4,0,12.4,12.4,54.35],
    litter1:["litter",-26.6,-20.6,-0.07,26,13.6,3],
    litter2:["litter",-28.2,-25.2,-0.11,44.4,18.3,3],
    litter3:["litter",-28.3,-21.1,-0.07,38.5,32.6,3],
    mop:["mop",-11.2,-12.5,0.03,18.8,11.4,53.66],
    trolley:["utilityCart",-16.5,-11.6,-0.05,21.2,11.1,40.57],
    basin:["basin",-11.2,-14,0,20.4,14.2,46.4],
    toilet:["toilet",0,-14.6,0,41,14.6,36.15],
    roll:["roll",-2.1,-3.4,0,2.4,2.1,5.3],
    soap:["soap",-1.3,-2,0.01,1.3,2,9.22],
    towel:["towel",0,-15.5,0.85,4.6,15.5,33.59],
    washer:["washer",-16.2,-16.1,0.1,16.7,16.2,53.09],
    luggage:["luggage",-12,-12,0,10,12,41],
    suitcase:["luggage",-4.8,-16.9,0,4.8,17,24.53],
    holdall:["holdall",-6.2,-15.8,-0.01,6.2,15.9,21.11],
    opencase:["opencase",-16.5,-24.8,0.26,16.5,23.8,5.03],
    case:["case",-16,-16,0,16,16,32],
    box04:["parcel",-19.7,-22.6,0,19.7,22.6,26.28],
    box07:["parcel",-5.9,-5.4,0,5.9,5.4,8.08],
    bag:["bag",-13,-10,0,22,10,16],
    shroudA:["shroud",-38.5,-15.6,-1.46,46.4,15.4,12.78],
    shroudB:["shroud",-35.9,-14.8,-5.37,44.1,16,10.35],
    shroudC:["shroud",-39.48,-16.26,-6.5,44.68,15.45,9.55],
    shroudD:["shroud",-35.1,-17.64,-3.64,43.42,16.22,11],
    shroudE:["shroud",-38.82,-17.49,-.73,44.75,15.96,16.74],
    shoe:["shoe",-2.7,-6,-2.04,2.7,6.5,2.04],
  };
  const trees=new Set(["tree","pine","cherry","dryTree","poplar","snag","grove","pines","woodland"]);
  const groundPlants=new Set(["bush","hedge256","plant","grass"]);
  const major=new Set(["car","hatchback","alarmcar","bus","train","van","truck","ambulance","arena",
                       "screen256","yardbox","skipbin","stands","truss128","truss256","truss320","lamp","pole",
                       "suv","delivery","pickup","shuttle","trauma","generator","supplyhumvee","cloth256"]);
  const wires=new Set(["wire512","trackwire512","trackwire64","wire256"]);
  // Four cutout textures drawn from stems, petioles, individual leaves and petals.
  // The mip chain retains small branches at normal gameplay distances.
  function foliageAtlas(gl) {
    const canvas=document.createElement("canvas");
    const size=512;
    canvas.width=canvas.height=2*size;
    const ctx=canvas.getContext("2d"), r=rand(597);
    function line(x,y,X,Y,width,color) {
      ctx.lineWidth=width; ctx.strokeStyle=color;
      ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(X,Y); ctx.stroke();
    }
    function leaf(x,y,a,length,w,luma) {
      ctx.save(); ctx.translate(x,y); ctx.rotate(a);
      ctx.beginPath(); ctx.moveTo(0,0);
      ctx.quadraticCurveTo(length*.52,w,length,0);
      ctx.quadraticCurveTo(length*.66,-w,0,0);
      ctx.fillStyle="rgb("+luma+","+luma+","+luma+")";
      ctx.fill(); ctx.restore();
    }
    for(let tile=0;tile<4;tile++) {
      ctx.save();
      ctx.translate(tile%2*size,Math.floor(tile/2)*size);
      ctx.beginPath();ctx.rect(5,5,502,502);ctx.clip();
      const pine=tile===2, blossom=tile===1;
      const count=pine?43:48;
      for(let i=0;i<count;i++) {
        const a=i*2.39996+r()*.3, d=(.38+.62*Math.sqrt(i/count))*(.74+.25*r());
        const x=253+216*d*Math.cos(a),y=250+212*d*Math.sin(a);
        const rootX=255+(x-255)*.35,rootY=320+(y-320)*.35;
        line(rootX,rootY,x,y,pine?2:2.8,"#666660");
        for(let j=0;j<(pine?6:4);j++) {
          const b=a+(r()-.5)*3.25;
          const X=x+Math.cos(b)*(15+r()*44),Y=y+Math.sin(b)*(15+r()*42);
          line(x,y,X,Y,1.8,"#8b8775");
          const n=pine?36:12;
          for(let k=0;k<n;k++) {
            const t=k/n;
            const u=x+(X-x)*t,v=y+(Y-y)*t;
            const ang=b+(k%2?1:-1)*(.36+r());
            const lum=Math.round(127+76*r()+42*t);
            if(pine) line(u,v,u+Math.cos(ang)*(15+13*r()),v+Math.sin(ang)*(15+13*r()),1+2*r(),"rgb("+lum+","+lum+","+lum+")");
            else if(blossom && r()<.67) {
              const radius=4+7*r();
              for(let p=0;p<5;p++) leaf(u,v,ang+p*TAU/5,radius,radius*.69,Math.min(255,lum+30*r()));
            } else leaf(u,v,ang,12+r()*19,5+r()*10,lum);
          }
        }
      }
      // Fade the tips before the square tile boundary. Lower mip levels then
      // produce an uneven round silhouette instead of little clipped rectangles.
      const edge=ctx.createRadialGradient(255,254,196,255,254,249);
      edge.addColorStop(0,"#fff");edge.addColorStop(1,"rgba(255,255,255,0)");
      ctx.globalCompositeOperation="destination-in";ctx.fillStyle=edge;
      ctx.fillRect(0,0,size,size);
      ctx.restore();
    }
    const t=gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D,t);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,canvas);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    return t;
  }
  // Local, fictional plates and fleet stencils. Mip levels filter tiny lettering.
  function fleetAtlas(gl) {
    const canvas=document.createElement("canvas");
    canvas.width=512;canvas.height=1024;
    const c=canvas.getContext("2d"),r=rand(841);
    for(const [i,label] of ["陕A·XD031","陕A·Q5937","陕A·B2086","陕A·U6132","陕A·W7926","陕A·G3085","120　急救","校内班车"].entries()){
      c.save(); c.translate(0,128*i);
      c.fillStyle=i<6?"#124681":"#c5c9c3";c.fillRect(0,0,512,128);
      c.strokeStyle=i<6?"#c3c5bf":"#a9b5b7";c.lineWidth=3;c.strokeRect(9,9,494,110);
      c.font='bold 91px "Microsoft YaHei","Noto Sans CJK SC",sans-serif';
      c.fillStyle=i<6?"#e5e5da":i===6?"#9d2624":"#144376";
      c.textAlign="center";c.textBaseline="middle";
      c.fillText(label,255,67,458);
      for(let j=0;j<780;j++){
        c.fillStyle="rgba(63,48,32,.17)";
        c.fillRect(4+r()*503,10+Math.sqrt(r())*113,1+r()*8,1+r()*4);
      }
      c.restore();
    }
    const texture=gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,canvas);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    return texture;
  }
  class Mesh {
    constructor(name,variant,distant) {
      const bounds=stock[name],kind=bounds?bounds[0]:name;
      this.data=[];
      this.r=rand(747+variant*1743+name.length*29);
      this.far=distant;
      this.name=name;
      this.kind=kind;
      this.variant=variant;
      if(kind.startsWith("w_") && typeof db!=="undefined" && db.joinery?.[kind]) this.window(db.joinery[kind]);
      else if(kind.startsWith("h_") && typeof db!=="undefined" && db.joinery?.[kind]) this.hardware(db.joinery[kind]);
      else if(["grove","pines","woodland"].includes(kind)) this.woodline();
      else if(trees.has(kind) && distant===2) this.crown([0,0,240],120,kind==="pine");
      else if(["poplar","snag","dryTree"].includes(kind)) this.winterTree();
      else if(trees.has(kind)||["bush","plant"].includes(kind)) this.foliage();
      else if(["suv","delivery","pickup"].includes(kind)||
         (distant&&["car","hatchback","alarmcar","van","bus","ambulance"].includes(kind))) this.utility();
      else this.furnish();
      if(bounds && this.data.length) this.fit(bounds);
    }
    hardware(polys) {
      for(const [c,...xyz] of polys) {
        const point=i=>[xyz[i]/1000,xyz[i+1]/1000,xyz[i+2]/1000];
        // SMD fronts use clockwise winding, WebGL uses counterclockwise.
        const four=xyz.length===12;
        this.face(point(0),point(four?9:6),point(four?6:3),four?point(3):null,
                  db.finishes[c],[1,2,7,8,15,18,22,24,26,30].includes(c)?5:0);
      }
    }
    window(parts) {
      for(const [l,b,z,r,t,h,c,e,slant] of parts){
        const a=[l,b-slant,z],u=[r,b-slant,z],v=[r,t-slant,z],w=[l,t-slant,z],
              A=[l,b,h],U=[r,b,h],V=[r,t,h],W=[l,t,h],edge=db.finishes[e];
        this.face(a,u,U,A,db.finishes[c],c===9?2:([1,2,7,8].includes(c)?5:0));
        this.face(u,v,V,U,edge);
        this.face(w,a,A,W,edge);
        this.face(A,U,V,W,edge);
        this.face(w,v,u,a,edge);
        if(t<=0) this.face(v,w,W,V,edge);
      }
    }
    fit(bounds) {
      // Keep the root or lamp post on the placement mark even on asymmetrical
      // silhouettes. Transform the normals using inverse transpose scales.
      const rooted=(trees.has(this.kind)&&!["grove","pines","woodland"].includes(this.kind))||this.kind==="lamp";
      const p=this.data,l=[Infinity,Infinity,Infinity],h=l.map(n=>-n),a=bounds.slice(1,4),b=bounds.slice(4);
      if(this.far===2 && trees.has(this.kind)) a[2]=b[2]*.48;
      for(let i=0;i<p.length;i+=13) for(let j=0;j<3;j++){
        l[j]=Math.min(l[j],p[i+j]);h[j]=Math.max(h[j],p[i+j]);
      }
      const factor=a.map((x,j)=>(b[j]-x)/(h[j]-l[j]||1));
      for(let i=0;i<p.length;i+=13){
        for(let j=0;j<3;j++) {
          const t=p[i+j], anchor=rooted && j<2 && l[j]<0 && h[j]>0;
          const f=anchor?(t<0?a[j]/l[j]:b[j]/h[j]):factor[j];
          p[i+j]=anchor?t*f:a[j]+(t-l[j])*f;
          p[i+5+j]/=f;
        }
        const d=Math.hypot(p[i+5],p[i+6],p[i+7])||1;
        for(let j=5;j<8;j++)p[i+j]/=d;
      }
    }
    vert(pt,normal,col,type=0,u=0,v=0) {
      this.data.push(...pt,u,v,...normal,100,...(Array.isArray(col)?col:rgb(col)),type);
    }
    face(a,b,c,d,color,type=0) {
      const n=norm(cross(unit(b,a),unit(c,a)));
      const col=Array.isArray(color)?color:rgb(color);
      for(const v of d ? [a,b,c,a,c,d]:[a,b,c]) this.vert(v,n,col,type);
    }
    ring(a,b,r0,r1,color,type=0,sides=7,caps=false) {
      const dir=unit(b,a);
      const u=norm(cross(dir,Math.abs(dir[2])>.94?[0,1,0]:[0,0,1]));
      const v=cross(dir,u);
      const at=i=>add(mult(u,Math.cos(TAU*i/sides)),mult(v,Math.sin(TAU*i/sides)));
      const col=Array.isArray(color)?color:rgb(color);
      for(let i=0;i<sides;i++) {
        const n=at(i),m=at(i+1);
        const p=add(a,mult(n,r0)),q=add(a,mult(m,r0));
        const P=add(b,mult(n,r1)),Q=add(b,mult(m,r1));
        this.vert(p,n,col,type); this.vert(q,m,col,type); this.vert(Q,m,col,type);
        this.vert(p,n,col,type); this.vert(Q,m,col,type); this.vert(P,n,col,type);
        if(caps) {
          this.face(a,q,p,null,color,type);
          this.face(b,P,Q,null,color,type);
        }
      }
    }
    rod(a,b,r,color=steel,sides=6) {
      this.ring(a,b,r,r,color,surface.metal,sides,true);
    }
    // Rounded horizontal contour, with an optional varying cross-section.
    profile(rows,color,type=0) {
      let prev;
      for(const [x,y,z,w,h,bevel] of rows) {
        const a=w*.5,b=h*.5,s=Math.min(bevel,a*.9,b*.9);
        const pts=[[-a+s,-b],[a-s,-b],[a,-b+s],[a,b-s],[a-s,b],[-a+s,b],[-a,b-s],[-a,-b+s]]
          .map(([u,v])=>[x+u,y+v,z]);
        for(let i=0;i<8;i++) {
          const j=(i+1)%8;
          if(prev) this.face(prev[i],prev[j],pts[j],pts[i],color,type);
          if(!prev || rows[rows.length-1][2]===z)
            this.face([x,y,z],pts[prev?i:j],pts[prev?j:i],null,color,type);
        }
        prev=pts;
      }
    }
    slab(x,y,z,w,h,d,color,bevel=1,type=0) {
      this.profile([[x,y,z-d/2,w,h,bevel],[x,y,z+d/2,w,h,bevel]],color,type);
    }
    ellipsoid(center,size,col,rough=0,type=0,n=9,m=5) {
      const rows=[];
      for(let i=0;i<=m;i++) {
        const z=-Math.PI/2+i*Math.PI/m;
        const row=[];
        for(let j=0;j<n;j++) {
          const a=j*TAU/n+.19*i;
          const u=pol(a,Math.cos(z),Math.sin(z));
          const factor=1+rough*(this.r()-.5);
          row.push(add(center,u.map((x,k)=>x*size[k]*factor)));
        }
        rows.push(row);
      }
      for(let i=0;i<m;i++) for(let j=0;j<n;j++) {
        const k=(j+1)%n;
        const a=rows[i],b=rows[i+1];
        if(i>0) this.face(a[j],a[k],b[k],null,col,type);
        if(i<m-1) this.face(a[j],b[k],b[j],null,col,type);
      }
    }
    spray(center,angle,width,height,tilt,color,tile) {
      const u=pol(angle,width*.5,0),v=pol(angle+Math.PI*.5,Math.cos(tilt)*height*.5,Math.sin(tilt)*height*.5);
      const n=norm(cross(u,v));
      const shade=tint(color,.76+.25*this.r());
      for(const i of [0,1,2,0,2,3]) {
        const x=i===1||i===2?1:-1,y=i>=2?1:-1;
        const a=add(center,add(mult(u,x),mult(v,y)));
        // Slightly domed, upward-biased normals soften the visible boundary
        // between intersecting sprays without turning leaves into solid masses.
        const N=norm(add([n[0]*.57,n[1]*.57,.42+Math.abs(n[2])*.36],mult(unit(a,center),.54)));
        this.vert(a,N,shade,surface.leaf,(tile%2+.5+.486*x)*.5,(Math.floor(tile/2)+.5-.486*y)*.5);
      }
    }
    crown(top,w,pine) {
      // Only for the campus-wide view. Two or three raked sprays per crown
      // still read in oblique views. Dormant trees have no overhead leaf layer.
      if(this.kind==="snag")return;
      const tone=this.kind==="dryTree"?0x796343:pine?0x315946:0x536943;
      for(let i=0;i<3;i++) {
        const a=i*2.4+this.variant*.8;
        this.spray(add(top,pol(a,w*.29,i*w*.15)),a+.6,w*1.86,
                   w*1.62,.18+.49*i,tint(tone,.79+i*.18),pine?2:0);
      }
    }
    woodline() {
      const pine=this.kind!=="grove",count=pine?(this.kind==="pines"?5:10):4;
      const scatter=rand(this.variant*35+522),far=this.far;
      for(let j=0;j<count;j++) {
        const a=j*2.4+scatter()*.42,dist=Math.sqrt((j+.17)/count)*(pine?330:183);
        const [x,y]=pol(a,dist,0),w=116+scatter()*28,h=470+152*scatter();
        if(far===2){this.crown([x,y,h*.8],w,pine);continue;}
        const tone=tint(pine?0x345c43:0x617849,.8+.36*scatter());
        const base=[x,y,0],head=[x+4,y-2,h];
        this.ring(base,head,12,1,0x695140,surface.bark,far?4:6);
        const n=far?9:38;
        for(let i=0;i<n;i++){
          const t=(i+.3)/n,b=i*2.4+a;
          const d=w*(pine?1-.75*t:Math.sqrt(1-t*.88)),z=h*((pine?.29:.54)+t*(pine?.72:.46));
          const tip=add([x,y,z],pol(b,d*.62,0));
          if(!far&&i%3===0)this.ring([x,y,z-(pine?-28:65)],tip,4,.7,0x725a46,surface.bark,4);
          this.spray(tip,b+1.54,d*(far?2:1.43)+13,d*1.63+33,pine&&i%2?-.44:1.25,
                     tint(tone,.8+.4*t),pine?2:0);
        }
      }
    }
    winterTree() {
      const bare=this.kind==="snag",poplar=this.kind==="poplar",far=this.far,r=this.r;
      const h=poplar?740:430,n=far?9:22,lean=r()*19-10;
      const wood=(a,b,t,u)=>this.ring(a,b,t,u,0x644d3d,surface.bark,far?3:6);
      const trunk=f=>[lean*f,Math.sin(f*7)*4,f*h];
      for(let j=0;j<4;j++)wood(trunk(j/4),trunk((j+1)/4),13-j*3.1,10-j*3.1);
      for(let i=0;i<n;i++){
        const f=(i+.2)/n,level=.25+.64*f,a=i*2.4+.31*r();
        const reach=(poplar?82:bare?73:146)*(.44+.72*r())*Math.sqrt(1-f*.57);
        const p=trunk(level),mid=add(p,pol(a,reach*.47,42+19*r()));
        const q=add(mid,pol(a+.23,reach*.58,poplar?116:53));
        wood(p,mid,5-2.2*f,2.7);wood(mid,q,2.7,.7);
        if(!far) for(let j=0;j<4;j++){
          const tip=add(q,pol(a+j*1.52,15+r()*27,12+r()*37));
          wood(j%2?q:mid,tip,1.15,.28);
          if(bare)wood(tip,add(tip,pol(a+j,15,18)),.47,.12);
        }
        if(bare)continue;
        for(let k=0;k<(far?2:6);k++){
          const b=k*2.4+a;
          this.spray(add(q,pol(b,23*r(),r()*62-31)),b,far?174:104,poplar?161:99,.45+2*r(),
                     tint(poplar?0x587442:0x8c6a3e,.68+r()*.55),0);
        }
      }
    }
    foliage() {
      const r=this.r,far=this.far,kind=this.kind;
      const bark=0x705340;
      const branch=(a,b,x,y)=>this.ring(a,b,x,y,bark,surface.bark,far?4:7);
      if(kind==="pine") {
        const h=365+r()*152;
        branch([0,0,-3],[0,0,h],11,1);
        for(let tier=0;tier<(far?6:15);tier++) {
          const f=tier/(far?6:15), z=h*(.21+f*.78);
          const count=far?3:8;
          for(let k=0;k<count;k++) {
            const a=k*TAU/count+tier*2.41+r()*.4;
            const d=(1-f)*(76+39*r())+11;
            const tip=pol(a,d,z-d*(.12+.18*r()));
            if(!far && k%2===0) branch([0,0,z],tip,2.1,.42);
            const col=tint(0x39624c,.79+f*.44+r()*.2);
            this.spray(pol(a,.6*d,z-.14*d),a-Math.PI/2,d*.95+23,d*1.16+24,-.39,col,2);
            if(!far || k%2===0) this.spray(pol(a,.48*d,z+.05*d),a,.98*d+33,42+d*.26,1.12,col,2);
          }
        }
        this.spray([0,0,h-10],0,26,67,1.53,0x578454,2);
        return;
      }
      if(kind==="bush"||kind==="plant") {
        const pot=kind==="plant";
        const radius=pot?21:41+r()*27;
        if(pot) {
          this.ring([0,0,0],[0,0,22],9,15,0xa57c60,0,14,true);
          this.ring([0,0,20],[0,0,24],16,16,0xd6b593,0,14,true);
        }
        for(let i=0;i<(far?10:39);i++) {
          const a=i*2.4,d=radius*Math.sqrt(r())*.84;
          const stem=pot?24:0;
          const end=pol(a,d,stem+radius*(pot?2.1:.75)-d*.33+r()*8);
          if(!far) branch([0,0,stem],end,.98,.2);
          this.spray(end,a,radius*(.81+.65*r()),radius*(pot?2:1.13),.4+1.4*r(),tint(pot?0x4f8445:0x5d8c40,.8+.42*r()),3);
        }
        return;
      }
      const cherry=kind==="cherry";
      const high=cherry?212+46*r():283+93*r();
      const wide=cherry?131+24*r():107+45*r();
      const palette=cherry?[0xffabb8,0xff9db2,0xffc5cc]:[0x5b783f,0x567749,0x446e4c,0x78834c];
      const tone=palette[this.variant%palette.length];
      const base=[0,0,-4],fork=[r()*21-10,r()*18-9,high*.35];
      const elbow=[fork[0]*.35,fork[1]*.35,high*.16];
      branch(base,elbow,13,9.2);
      branch(elbow,fork,9.35,7.8);
      if(!far) for(let i=0;i<6;i++) branch([0,0,22],pol(i*1.05,18+r()*11,0),8,1);
      // Staggered scaffold limbs, fine forks and differently inclined leaf clusters.
      const branches=far?8:13;
      for(let k=0;k<branches;k++) {
        const f=k/branches,a=k*2.4+r()*.4;
        const d=wide*(.72+.3*r())*Math.sqrt(1-f*.91);
        const z=high*(.59+.42*f);
        const e=pol(a+.13,d*.34,z*.79);
        const tip=pol(a,d*.74,z);
        if(!far || k%2===0) {
          branch(fork,e,5-f*1.8,2.9);
          branch(e,tip,3.05,.8);
        }
        const count=far?1:4;
        for(let j=0;j<count;j++) {
          const b=a+(j-1.45)*.71+r()*.43;
          const p=add(tip,pol(b,far?0:wide*(.14+.19*r()),(r()-.34)*high*.15));
          if(!far) {
            branch(e,p,1.77,.52);
            branch(p,add(p,pol(b+.6,15,21)),.68,.14);
          }
          const col=tint(tone,(.94+.23*f)*(.91+.24*r()));
          const w=wide*(far?1.23:.56+.29*r());
          for(let i=0;i<(far?4:7);i++) {
            const face=i*2.4+b;
            const offset=pol(face,(r()-.48)*w*.6,(r()-.48)*w*.39);
            this.spray(add(p,offset),face,w,w*(.62+.3*r()),.24+r()*2.53,col,cherry?1:0);
          }
        }
      }
    }
    arena() {
      // Sweep the architectural profile around the arena axis. Recessed seams
      // and small variations in the anodized panels follow the curved surface.
      const N=136,theta=TAU/N;
      const band=(r,z,R,Z,color,mat=surface.metal,seams=false)=>{
        const slope=Math.atan2(R-r,Z-z);
        const normal=a=>pol(a,Math.cos(slope),-Math.sin(slope));
        for(let j=0;j<N;j++) {
          const start=j*theta, end=start+theta;
        const inner=t=>pol(t,r || Math.min(938/Math.abs(Math.cos(t)),720/Math.abs(Math.sin(t))),z);
        const a=inner(start),b=inner(end),c=pol(end,R,Z),d=pol(start,R,Z);
          const n=normal(start),m=normal(end);
          const shade=tint(color,seams?.91+.14*this.r():1);
          this.vert(a,n,shade,mat);this.vert(b,m,shade,mat);this.vert(c,m,shade,mat);
          this.vert(a,n,shade,mat);this.vert(c,m,shade,mat);this.vert(d,n,shade,mat);
          if(seams) {
            const inset=(j%8===0?4.1:1.6);
            this.face(pol(start,r+1,z),pol(start+inset/r,r+1,z),
                      pol(start+inset/R,R+1,Z),pol(start,R+1,Z),0x634e3d,mat);
          }
        }
      };
      band(0,215,1235,215,0x745639);
      band(1235,215,1240,227,0x564935);
      const radius=t=>1239+159*(1-(1-t)**1.82);
      for(let i=0;i<8;i++) {
        const r=radius(i/8),R=radius((i+1)/8),z=227+i*43;
        band(r,z,R,z+41,0xd49b45,surface.metal,true);
        band(R,z+41,R,z+43,0x786046);
      }
      band(1398,571,1406,581,0xc2aca1);
      band(1406,581,1406,593,0xa68a5c);
      band(1406,593,1392,602,0xded6b7);
      band(1392,602,1306,618,0x727c83);
      band(1306,618,985,646,0x64727f);
      band(985,646,912,655,0xa7b0ad);
      band(912,655,903,669,0x213442);
      band(903,669,865,681,0x768b90);
      for(let j=0;j<10;j++) {
        const r=865-j*86;
        band(r,681+j*6,r-84,686+j*6,0x417b9a,surface.glass);
        band(r-84,686+j*6,r-86,687+j*6,0x233647);
      }
      for(let j=0;j<68;j++) {
        const a=TAU*j/68;
        this.rod(pol(a,864,682),pol(a,10,742),3.2,0x213341,4);
      }
      this.ring([0,0,737],[0,0,744],69,68,0x546267,0,24,true);
      // Concentric ceiling baffle with individual timber fins.
      this.ring([0,0,483],[0,0,550],324,324,steel,5,72,true);
      this.ring([0,0,471],[0,0,484],51,51,nickel,5,36,true);
      this.ring([0,0,470],[0,0,471],42,42,0xffeac2,3,36,true);
      for(let j=0;j<36;j++) {
        const a=TAU*j/36,b=TAU*(j+.82)/36;
        this.face(pol(a,51,472),pol(b,51,472),pol(b,309,472),pol(a,309,472),0xc89664);
        this.face(pol(a,309,472),pol(b,309,472),pol(b,309,483),pol(a,309,483),0x805337);
        for(const t of [a,b])
          this.face(pol(t,51,472),pol(t,309,472),pol(t,309,483),pol(t,51,483),0x845730);
      }
      for(const x of [-496,496]) {
        const p=(i,r,z)=>add([x,0,0],pol(i*TAU/16,r,z));
        for(let i=0;i<16;i++) {
          this.rod(p(i,11,125),p(i+1,11,125),1.4,0xc23520);
          this.rod(p(i,11,124),p(i+1,7,109),.42,0xe5ded2,4);
          this.rod(p(i,11,124),p(i-1,7,109),.42,0xe5ded2,4);
        }
      }
    }
    barrierWire() {
      const frame=0x5d6865, rust=0x553b2b, wire=0x99a19a;
      // The spun wire is alpha-tested by the scene shader. One world-space
      // UV quad per bay, with an unmeshed silhouette in distant / shadow passes.
      const line=(a,b,r,c)=>this.ring(a,b,r,r,c,surface.metal,4);
      if(this.far) {
        for(const y of [-254,0,254]) line([0,y,0],[0,y,151],2,frame);
        for(const z of [127,157]) line([0,-256,z],[0,256,z],1.75,frame);
        return;
      }
      for(const [y,h] of [[-256,5],[256,5],[256,127],[-256,5],[256,127],[-256,127]])
        this.vert([0,y,h],[1,0,0],wire,surface.chain,y,h);
      for(const y of [-254,-128,0,128,254]) {
        line([0,y,1],[0,y,129],2.4,frame);
        line([0,y,127],[13,y,162],1.6,wire);
        line([0,y,0],[0,y,8],3.8,rust);
      }
      for(const z of [6,127]) line([0,-256,z],[0,256,z],1.65,frame);
      for(const s of [-1,1]) line([2,254*s,13],[2,134*s,118],1.15,frame);
      for(const h of [136,147,159]) {
        const x=(h-127)*13/35;
        line([x,-256,h],[x,256,h],.54,wire);
        for(let y=-249;y<251;y+=23) {
          this.face([x-.4,y-3.5,h-3.7],[x+.4,y+.8,h],[x,y+3,h+4.9],null,wire);
          this.face([x-.4,y-3.2,h+4.5],[x+.4,y+1.7,h],[x,y+3,h-3.9],null,wire);
        }
      }
    }
    bicycle() {
      const frame=[0x245560,0x76251d,0xba892a,0x415269][this.variant];
      const a=[-4,0,11],b=[-9,0,31],c=[12,0,32],d=[14,0,26],e=[-20,0,12],f=[20,0,12];
      const tube=(p,q,r=.85,color=frame)=>this.ring(p,q,r,r,color,surface.metal,this.far?4:6);
      for(const [p,q] of [[a,b],[b,e],[e,a],[b,d],[d,a],[c,d],[d,f]])tube(p,q);
      for(const x of [-20,20]) {
        const N=this.far?12:24;
        const rim=(i,r)=>[x+r*Math.cos(i*TAU/N),0,12+r*Math.sin(i*TAU/N)];
        for(let i=0;i<N;i++) {
          tube(rim(i,10.95),rim(i+1,10.95),1.05,0x141719);
          if(this.far)continue;
          tube(rim(i,9.95),rim(i+1,9.95),.46,nickel);
          if(i%2===0)tube([x,i%4?1:-1,12],rim(i,10),.125,0x788786);
        }
        tube([x,-1.7,12],[x,1.7,12],1,steel);
      }
      tube(b,[-10,0,36],1,nickel);
      this.ellipsoid([-10,0,36],[5,3.3,1.4],black);
      tube(c,[11,0,39],1.1,nickel);
      for(const s of [-1,1]){
        tube([11,0,39],[7,s*7,41],.77,nickel);
        tube([7,s*7,41],[4,s*10,42],1.15,black);
        if(this.far)continue;
        tube([-20,s*2,12],[-4,s*2,11],.5,steel);
        tube([-4,s*2,11],[-4+s*3,s*3,11+s*3],.55,nickel);
        this.slab(-4+s*3,s*4.2,11+3*s,2.3,2,.9,black);
      }
      this.ring([-4,-1,11],[-4,-1.8,11],3.8,3.8,steel,5,12,true);
      tube([-8,0,11],[-11,6,.2],.54,steel);
      if(!this.far) {
        this.slab(-20,0,26,14,6,1,steel);
        tube(e,[-22,0,26],.56,steel);
        tube([-25,0,26],b,.56,steel);
        this.slab(-27,0,25,1,2,2,0xa4261d);
      }
    }
    stencil(i,center,side,height) {
      const n=norm([side[1],-side[0],0]);
      for(const [u,v] of [[0,1],[1,1],[1,0],[0,1],[1,0],[0,0]]) {
        const p=add(add(center,mult(side,u-.5)),[0,0,height*(.5-v)]);
        this.vert(p,n,0xffffff,surface.plate,.01+.98*u,(i+.03+.94*v)/8);
      }
    }
    utility() {
      // Shared low-detail silhouette for the overview. Near utility vehicles
      // have a separate loading body, roof rails, glazing and wheel recesses.
      const k=this.kind,box=k==="delivery",pickup=k==="pickup",coach=k==="bus",cab=k==="ambulance";
      const hatch=k==="hatchback",saloon=k==="car"||k==="alarmcar",van=k==="van"||cab;
      const pickupLike=box||pickup,front=coach?94:van?75:saloon?48:46;
      const rear=pickupLike?-20:saloon?-65:-97,base=coach?51:44,roof=coach?95:van?89:78;
      const paint=box||coach||cab?0x999e96:this.name==="taxi"?0xae8a43:k==="alarmcar"?0xb1783d:
                  [0x3b535f,0x614443,0x9f9e91,0x4f5652][this.variant];
      const cabinX=(front+rear)/2,cabinL=front-rear,w=36,m=surface.metal;
      this.profile([[0,0,9,191,65,8],[0,0,20,200,72,7],[0,0,base-6,198,71,8],
                    [-2,0,base,191,68,9]],paint,surface.paint);
      this.profile([[cabinX,0,base,cabinL,67,6],[cabinX-6,0,roof-4,cabinL-(coach?6:saloon?46:23),59,6]],0x203340,surface.glass);
      this.slab(cabinX-6,0,roof-2,cabinL-(coach?6:saloon?46:23),59,5,paint,4,surface.paint);
      if(box||cab) this.slab(-60,0,55,78,72,78,paint,2.6,surface.paint);
      if(pickup)this.slab(-60,0,base+.3,74,63,1.3,black,1);
      if(!this.far){
        this.slab(98,0,23,4,59,7,0x3c4242,1.8,m);
        this.slab(99,0,35,2,28,11,black,.5);
        for(let i=0;i<4;i++)this.slab(100,0,31+2.5*i,.8,28,.62,0x777e7a,.16,m);
        this.slab(-99,0,20,4,61,6,steel,1.8,m);
      }
      for(const s of [-1,1]){
        this.slab(-3,36*s,19,175,1.8,3,0x353837);
        for(const u of [-65,63]){
          const pt=t=>[u,t*s,14];
          this.ring(pt(26),pt(37),14,14,0x151919,0,this.far?7:16,true);
          if(this.far)continue;
          for(let n=0;n<10;n++){
            const clip=t=>[u+15*Math.cos(t*Math.PI/10),s*36.5,14+15*Math.sin(t*Math.PI/10)];
            this.rod(clip(n),clip(n+1),1.36,0x2c2e2c,4);
          }
          this.ring(pt(37),pt(38),9,8,0x66706f,m,12,true);
          this.ring(pt(38),pt(38.5),3,3,0x272e2e,m,10,true);
          for(let j=0;j<6;j++){
            const dot=a=>[u+5*Math.cos(a),s*38.4,14+5*Math.sin(a)];
            this.rod(dot(j*TAU/6),dot(j*TAU/6+.17),1.14,black,5);
          }
        }
        this.rod([cabinX,33*s,base],[cabinX-5,29*s,roof-3],1.5,black,4);
        this.slab(98,s*23,base-8,3,15,8,0x9c9d86,1,m);
        this.slab(-98,s*25,base-8,3,10,11,0x733331,.7,m);
        if(this.far) continue;
        this.rod([front-2,s*32,base],[front-17,s*27,roof-2],1.8,paint);
        this.rod([rear+1,s*32,base],[rear+4,s*28,roof-2],2.1,paint);
        this.rod([front-2,s*18,base+.6],[front-6,s*5,base+5],.54,black,4);
        this.rod([45,s*24,base+.4],[90,s*20,base+.4],.35,steel,4);
        this.slab(98,s*24,base-8,2,12,5,0xc0baa5,1,m);
        this.slab(98,s*17,base-8,2,3,5,0xbb6d2e,.6,m);
        this.slab(-99,s*26,base-12,3,9,2,0xa46e32,.3,m);
        if(pickup){
          this.slab(-60,s*33,base+2,78,4,6,steel);
          this.slab(-98,0,base+2,3,68,6,steel);
          for(let j=1;j<=5;j++)this.slab(-61,s*5*j,base+1.1,68,1.8,1.3,steel);
        }else if(box){
          this.slab(-99,s*17,56,2,33,73,0x8b908a,.7,m);
          this.rod([-100,s*10,29],[-100,s*10,85],1,nickel);
          for(let j=0;j<6;j++)this.slab(-61,s*36,39+9*j,72,1.46,.92,0x8b8f8a,.4,m);
        }else{
          this.rod([-90,s*23,roof+2],[21,s*23,roof+2],1.3,black);
          this.rod([-56,s*33,base],[-61,s*29,roof-3],2,black);
        }
        const doorX=pickupLike?12:-14;
        for(const x of [doorX-30,doorX,doorX+31]){
          this.rod([x,s*36,18],[x,s*34.7,base],.42,black,4);
          if(x<=doorX)this.slab(x+6,s*35.5,base-5,7,1.4,1.6,nickel);
        }
        this.rod([36,s*32,base],[36,s*38,base+8],1.25,steel);
        this.ellipsoid([36,s*38,base+9],[3.8,4.1,4],paint,0,m,7,4);
        this.stencil(1+this.variant,[s*100,0,22],[0,s*18,0],7);
        for(let j=0;j<15;j++){
          const u=this.r()*140-75,z=15+this.r()*6;
          this.face([u,s*36,z],[u+10,s*36,z+.2],[u+4,s*36,z+1],null,0x514739);
        }
      }
    }
    saloon() {
      // A pressed-metal waistline with a compound-curved bonnet, trunk and
      // fender shoulders. Keep wheels, wing mirrors and lamp clusters outside it.
      const compact=this.kind==="hatchback", alarm=this.kind==="alarmcar";
      const M=surface.metal, G=surface.glass, tyre=0x171b1c;
      const wreck=this.name==="wreck"||this.name==="wreckSedan",taxi=this.name==="taxi";
      const body=wreck?0x5b5048:taxi?0xac8844:alarm?0xb1783d:[0x35505d,0x633b36,0xaaa99a,0x48514c][this.variant];
      const lx=compact ? .765 : 1, ly=compact ? .85 : 1, lz=compact ? .9 : 1;
      const start=this.data.length;
      const profile=(rows,color=body,t=surface.paint)=>this.profile(rows,color,t);
      const bar=(x,y,z,w,h,d,c,b=1,t=M)=>this.slab(x,y,z,w,h,d,c,b,t);
      const line=(a,b,r,c=steel)=>this.ring(a,b,r,r,c,M,6);
      const lip=tint(body,.66);
      profile([[0,0,8,197,72,12],[-1,0,13,213,79,10],[-2,0,17,218,85,11]],lip);
      profile([[-2,0,17,218,85,11],[-2,0,23,217,87,10],[-2,0,31,214,86,10],
               [-2,0,35,209,83,12],[-4,0,38,193,80,11]]);
      profile([[-2,0,19,220,87,10],[-2,0,22,220,88,10],[-2,0,23.5,218,87,10]],0x343837);
      const back=compact?-91:-76, upper=compact?-70:-48;
      profile([[(back+57)/2,0,37,57-back,80,6],[(upper+23)/2,0,59,23-upper,68,8]],0x253e4d,G);
      profile([[(upper+23)/2,0,59,25-upper,70,9],[(upper+23)/2,0,63,18-upper,63,9],
               [(upper+23)/2,0,64,10-upper,48,8]]);
      for(const s of [-1,1]){
        // Lamp clusters, plates, grille and scratched rubber bumper trim.
        const x=s>0?105:-109;
        bar(x,0,26,4,42,10,black);
        bar(x+s*2,0,21,2,22,7,0x215b8d,.45);
        bar(x+s*2.9,0,25,1,23,.7,nickel,.1);
        if(!this.far)this.stencil(alarm?0:this.variant+1,[x+s*3.13,0,21],[0,s*21.7,0],6.6);
        for(const q of [-1,1]){
          bar(x,q*27,29,4,17,7,s>0?0xc4c7ac:0x7f1715,1.5,alarm?surface.beacon:M);
          bar(x+s*2,q*21,29,1,4,4,s>0?0x718993:0xd2b8a5,.45);
          bar(x-1.75*s,q*36,29,5,4,6,0xde7734,1,alarm?surface.beacon:M);
        }
        if(s>0) for(const z of [26,28.5,31])bar(107,0,z,.8,34,.68,0x788284,.15);
        const px=(x,y,z)=>[x,y*s,z];
        for(const [a,b,w,c] of [[[55,0,37],[22,0,60],2.6,body],[[back+2,0,37],[upper,0,60],4.4,body],
             [[-11,0,37],[-15,0,60],2,black]]){
          line(px(a[0],39,a[2]),px(b[0],33,b[2]),w,c);
        }
        line(px(back+4,39.9,38),px(56,39.9,38),.95,steel);
        line(px(upper,33,60),px(22,33,60),.92,nickel);
        bar(-5,s*43.4,24,103,1.4,2.2,0x363737);
        for(const u of [-50,-11,43])line(px(u,43.7,12),px(u,43,36),.47,black);
        for(const u of [-40,1])bar(u,s*43.6,33,8,1.6,1.4,nickel,.45);
        line(px(45,39,39),px(44,45,44),1.6);
        this.ellipsoid(px(43,46,44),[4,5,3.3],body,0,M,8,5);
        if(!this.far){
          line(px(56,29,38.3),px(91,25,38.3),.41,steel);
          for(let i=0;i<25;i++){
            const u=-51+this.r()*105,z=14+this.r()*3;
            this.face(px(u,43.5,z),px(u+2+this.r()*7,43.5,z+.4),px(u+3,43.51,z+this.r()*2),null,0x655043);
          }
          line(px(55,6,39.4),px(50,26,42.8),.56,black);
          for(let i=0;i<7;i++){
            const u=-42+this.r()*58,z=11+this.r()*11;
            this.face(px(u,43.7,z),px(u+15,43.7,z+.35),px(u+5,43.72,z+.79),null,0x725f4d);
          }
        }
        for(const cx of [-69,68]) {
          const centre=(w)=>px(cx,w,14);
          this.ring(centre(36),centre(44),16,16,0x101515,0,20,true);
          this.ring(centre(40),centre(45),14.1,13.4,tyre,0,20,true);
          this.ring(centre(45),centre(45.3),9.5,8.5,0x4a5050,M,18,true);
          this.ring(centre(45.3),centre(46),3.4,3.2,nickel,M,10,true);
          if(this.far)continue;
          const pt=(a,r,w)=>px(cx+r*Math.cos(a),w,14+r*Math.sin(a));
          for(let i=0;i<10;i++){
            const a=TAU*i/10;
            this.face(pt(a-.31,3,45.8),pt(a+.29,3,45.8),pt(a+.18,8.5,45.5),pt(a-.1,8.5,45.5),0xb0b5b3,M);
            line(pt(a/2,16,44.3),pt(a/2+TAU/20,16,44.3),.91,lip);
          }
        }
      }
      if(taxi){
        bar(-13,0,66,10,23,6,0xccc4a3,1.7);
        for(let j=-3;j<=3;j++)bar(-8,2.4*j,66,.6,1.1,3,0x30392d,.1);
      }
      if(wreck){
        // Compressed bonnet, dropped bumper and an offset pattern of cracks.
        for(let j=start;j<this.data.length;j+=13){
          const crush=Math.max(0,(this.data[j]-63)/50),across=this.data[j+1];
          this.data[j]-=crush*(12+7*Math.sin(across*.12));
          this.data[j+2]+=crush*(this.data[j+2]>27?7:-5)*(.75+.4*Math.sin(across*.25));
        }
        for(let i=0;i<10;i++){
          const a=i*2.4,u=Math.cos(a)*(7+this.r()*10),v=Math.sin(a)*7;
          line([40,-13,48.9],[40-1.52*v,u-13,48.9+v],.28,0x909d95);
        }
      }
      if(alarm){
        bar(52,0,42,2,3.7,1.65,0xc61a11,.2,surface.light);
        bar(-98,0,38.1,2,33,1.1,0x7c211e);
      }
      if(compact)bar(-76,0,60,13,64,2,lip,3);
      for(let j=start;j<this.data.length;j+=13){
        this.data[j]*=lx; this.data[j+1]*=ly; this.data[j+2]*=lz;
      }
    }
    vehicle() {
      const k=this.kind;
      const train=k==="train", coach=k==="bus", van=k==="van"||k==="truck"||k==="ambulance";
      const large=train||coach;
      const length=train?672:coach?467:van?222:191;
      const width=train?124:coach?98:van?86:79;
      const body=large?0xaeb1ab:k==="van"?[0x727975,0x537076,0x9d998c,0x485153][this.variant]:
                 van?0xa8b6b5:[0x2c5770,0x9f3933,0xf4f0dd,0x4d5661][this.variant%4];
      const half=length/2,w=width/2, roof=train?139:coach?123:van?98:62;
      const belt=large?64:van?51:38;
      const L=large?length-7:van?length-35:length*.65;
      const U=large?L-10:van?L-20:L*.62;
      const offset=large?0:van?-14:-7;
      this.profile([[0,0,11,length-17,width-8,10],[0,0,17,length,width-3,8],[0,0,belt-5,length,width,7],
        [0,0,belt,length-8,width-3,6]],body,surface.paint);
      this.profile([[offset,0,belt,L,width-5,6],[offset-2,0,roof-5,U,width-15,8]],0x243d4a,surface.glass);
      this.profile([[offset-2,0,roof-5,U+1,width-13,8],[offset-2,0,roof,U-7,width-19,8]],body,surface.metal);
      this.slab(0,0,11,length-16,width-10,9,black,5);
      for(const s of [-1,1]) {
        const x=(half-1)*s;
        this.slab(x,0,17,5,width-12,6,steel,2,surface.metal);
        this.slab(x,0,belt*.66,4,26,10,black,2);
        this.slab(x+s*3,0,belt*.66,1,15,5,s>0?0xa1b1ae:0x4281a8,1);
        this.stencil(5,[x+s*3.7,0,belt*.66],[0,s*19,0],5.5);
        for(const q of [-1,1]) {
          this.slab(x+s,q*w*.65,belt-8,3,17,7,s>0?0xaba790:0x782e25,1,surface.metal);
          const cx=s*length*.31, cz=large?18:13;
          this.ring([cx,q*(w-13),cz],[cx,q*(w+2),cz],cz,cz,0x151b20,0,14,true);
          this.ring([cx,q*(w+2),cz],[cx,q*(w+3),cz],cz*.62,cz*.58,nickel,surface.metal,12,true);
          this.rod([cx,q*(w+3),cz],[cx,q*(w+4),cz],cz*.29,steel);
          for(let j=0;j<7;j++){
            const bolt=f=>[cx+.42*cz*Math.sin(f),q*(w+3.1),cz+.42*cz*Math.cos(f)];
            const angle=TAU*j/7;
            this.rod(bolt(angle),bolt(angle+.12),.94,black,4);
          }
        }
        const n=large?(train?12:9):van?3:2;
        for(let j=1;j<n;j++) {
          const t=j/n-.5;
          this.rod([offset+t*L,s*(w-2),belt],[offset-2+t*U,s*(w-7),roof-3],large?2.6:1.7,body);
          if(!large) this.slab(offset+t*L+8,s*w,belt-8,8,1.6,2,nickel);
        }
        if(large) this.slab(0,s*w,42,length-9,2,11,train?0x208a86:0x34658a,1);
        else {
          const x=offset+L*.32;
          this.rod([x,s*(w-3),belt+2],[x,s*(w+4),belt+7],1.3,steel);
          this.ellipsoid([x,s*(w+6),belt+7],[3,6,3.3],body,0,surface.metal);
        }
      }
      if(large) for(const s of [-1,1]) this.slab(s*length*.25,0,roof+4,76,46,10,nickel,4);
      if(k==="van")for(const s of [-1,1]){
        this.slab(111,0,39,3,34,11,black,.7);
        for(let j=0;j<4;j++)this.slab(113,0,35+2.5*j,.8,32,.7,0x767c78,.2);
        for(let j=0;j<3;j++){
          const x=-78+51*j;
          this.rod([x,s*w,17],[x,s*(w-1),belt],.53,black,4);
          this.slab(x+8,s*w,43,8,1.7,1.7,steel);
        }
        this.rod([-103,s*41,52],[-100,s*36,94],2.5,body);
        this.rod([78,s*41,52],[64,s*36,94],2.2,body);
        this.rod([-101,s*w,50],[81,s*w,50],1.15,black,4);
        this.rod([-93,s*27,98],[52,s*27,98],1.4,steel,5);
        this.slab(-109,s*17,69,3,33,54,body,1,surface.paint);
        this.slab(-111,s*17,71,2,30,37,0x25343a,1,surface.glass);
        for(let j=0;j<24;j++){
          const x=this.r()*150-78,z=19+this.r()*12;
          this.face([x,s*43,z],[x+12,s*43,z+.35],[x+7,s*43,z+1.2],null,0x64594b);
        }
      }
      if(coach){
        // Route 031, dark mullions, separate driver door and a rain stripe.
        // No bitmap lettering is baked into the shader.
        const face=half+1.7;
        this.slab(face,0,108,3,61,13,0x121a1c,.7);
        for(const [d,digit] of [0,3,1].entries()) {
          const y=13*(d-1);
          for(const i of (digit===0?[0,1,2,4,5,6]:digit===3?[0,2,3,5,6]:[2,5])){
            const [u,z,h,t]=[[0,112,6,1.2],[-3,110,1.2,3],[3,110,1.2,3],[0,108,6,1.2],
                  [-3,106,1.2,3],[3,106,1.2,3],[0,104,6,1.2]][i];
            this.slab(face+1.8,y+u,z,.86,h,t,0xc48b39,.2,surface.light);
          }
        }
        this.rod([half-2,0,65],[half-6,0,104],1.3,black);
        this.slab(half+.7,0,53,3,59,4,black,1);
        for(let i=0;i<4;i++)this.slab(half+2,0,33+i*3,2.5,33,1,nickel);
        for(const s of [-1,1]){
          this.rod([half-4,s*42,104],[half+8,s*58,109],1.3,steel);
          this.rod([half+8,s*58,109],[half+8,s*58,92],1.4,black);
          this.slab(half+8,s*57,92,5,7,15,black,1);
          this.slab(half+5,s*57,92,1.4,6,12,nickel,.6,surface.glass);
          this.rod([half-1,s*24,65],[half-3,s*5,76],.95,black);
          this.slab(-40,s*49,63.5,348,2.5,3.8,black);
          this.stencil(7,[62,s*50,55],[-55*s,0,0],12);
          this.slab(-14,s*49.2,26.5,413,2,2,steel);
          for(let i=0;i<7;i++)this.slab(-198,s*49.4,33+i*3,36,1.5,1.5,0x2d3636);
          for(let i=-4;i<=4;i++){
            const u=i*50;
            this.slab(u,s*47.9,86,48,1.6,1.7,0x45515a);
            this.slab(u,s*48,58,2.2,1.3,6.6,i===4?0xd3973b:0x63737a);
            this.slab(u,s*49.4,15.3,4,1.8,1.6,0xab5e24);
            if(i<3)this.slab(u,s*49.2,40,.58,1.3,43,0x323e48,.17);
          }
          for(const x of [-45,182]){
            for(const u of [-12,12]){
              this.slab(x+u,s*49.4,57,24,2.2,94,0x222526);
              this.slab(x+u,s*50.7,72,20,1.8,57,0x162132,1,surface.glass);
              this.slab(x+u,s*50.9,26,20,1.8,26,0x304e65);
              this.slab(x+u,s*51,12,21,2.4,3,0x6f726e);
            }
          }
          for(const x of [-116,116])for(let n=0;n<8;n++){
            this.slab(x-29+n*8,0,roof+9,2,37,2,0x717775);
          }
          for(let n=0;n<5;n++){
            const x=-170+this.r()*270,z=31+this.r()*21;
            this.face([x,s*50,z],[x+12,s*50,z+.5],[x+3,s*50,z+1.7],null,0x625c55);
          }
        }
      }
      if(k==="ambulance") {
        this.slab(-34,0,roof+2,111,71,6,0xd8dad6,4);
        this.slab(-26,0,roof+7,48,44,6,steel,3);
        for(const s of [-1,1]){
          this.slab(-29,s*43,63,114,3,62,0xe3e5e4,2);
          this.slab(-29,s*45,46,111,2,4,0x9f3127);
          this.slab(-29,s*45,62,29,2,9,0x268383);this.slab(-29,s*45,62,9,2,29,0x268383);
          for(const x of [-66,9])this.slab(x,s*45,87,13,3,5,x>0?0x3579a8:0xae3725,1);
          this.slab(-106,s*19,64,2,36,57,0xe0e2da);
          this.slab(-107.5,s*19,69,1.6,31,20,0x2c454e,1,surface.glass);
          this.slab(-108,s*9,43,1.4,7,2,black);
        }
      }
      if(k==="ambulance") {
        this.slab(23,0,roof+3,15,53,6,0xec373a,2,surface.light);
        for(const s of [-1,1]) {
          this.slab(0,s*w,34,length-16,2,9,0xd73732);
          this.slab(-39,s*(w-1),36,7,3,22,0xd73732);
          this.stencil(6,[-32,s*45,79],[-56*s,0,0],12);
        }
      }
    }
    hedge() {
      const r=this.r,far=this.far;
      // Several rooted plants overlap. Keep the run parallel to X even when
      // changing the leaf pattern. Atlas 0 and 3 carry separate leaf sprays.
      const tones=[0x497348,0x517a43,0x456f40,0x576f37];
      for(let j=0;j<7;j++) {
        const x=(j-3)*32,y=r()*12-6,h=96+13*r()-3*Math.abs(j-3);
        const crown=tones[(j+this.variant)%4];
        this.ring([x,y,0],[x+3,y,h*.8],3.5,1,0x68503b,surface.bark,far?4:6);
        for(let k=0;k<(far?8:24);k++) {
          const f=(k+r())/(far?8:24),a=2.4*k+j*1.9;
          const z=31+(h-28)*f,reach=(1-f*f)*22+6;
          const point=[x+Math.cos(a)*reach*.55,y+Math.sin(a)*reach,z];
          if(!far && k%4===0)
            this.ring([x,y,z*.39],point,1.8,.42,0x635341,surface.bark,5);
          this.spray(point,a+.84,(far?69:44)+17*r(),(far?79:51)+17*r(),
                     .42+1.1*r(),tint(crown,.66+.42*f+.17*r()),k%3?3:0);
        }
      }
      // Keep each variant's full extent aligned to the same collision volume.
      const peak=[0,0,0];
      for(let i=0;i<this.data.length;i+=13) {
        for(let k=0;k<2;k++) {
          const limit=k?54:128, v=this.data[i+k];
          if(Math.abs(v)>limit-15) this.data[i+k]=Math.sign(v)*(limit-15+15*Math.tanh((Math.abs(v)-limit+15)/15));
        }
        this.data[i+2]=Math.max(0,this.data[i+2]);
        for(let k=0;k<3;k++)peak[k]=Math.max(peak[k],Math.abs(this.data[i+k]));
      }
      for(let i=0;i<this.data.length;i+=13) {
        this.data[i]*=128/peak[0];
        this.data[i+1]*=54/peak[1];
        this.data[i+2]*=136/peak[2];
      }
    }
    worksite() {
      const r=this.r,far=this.far,sides=[-1,1];
      const steelplate=(x,y,z,w,d,h,c)=>this.slab(x,y,z,w,d,h,c,.65,surface.metal);
      const strip=(a,b,c,d,color,type=surface.metal)=>this.face(a,b,c,d,color,type);
      // Trapezoidal steel flutes and narrow streaks below the top capping.
      const sheet=(s,offset,length,z,Z,rise,count,paint)=>{
        const p=length/count;
        const corner=(i,h,t)=>[s*(offset+rise*t),s*(p*i-length/2),h];
        for(let i=0;i<count;i++) {
          const c=tint(paint,.88+.17*r());
          const edges=far?[[0,0],[1,0]]:[[0,0],[.48,0],[.62,1],[.87,1],[1,0]];
          for(let j=1;j<edges.length;j++){
            const [a,u]=edges[j-1], [b,v]=edges[j];
            strip(corner(i+a,z,u),corner(i+b,z,v),corner(i+b,Z,v),corner(i+a,Z,u),
                  tint(c,[1,.88,.68,1.14,.81][j]));
          }
          if(far || r()>.71)continue;
          const v=i+.04+r()*.26;
          for(let j=0;j<3;j++){
            const u=v+.038*j;
            this.face(corner(u,Z,.04),corner(u+.036,Z,.04),corner(u+.01,Z-3-r()*31,.04),
                      null,j===0?0x774b35:0x524036,surface.metal);
          }
        }
      };
      if(this.kind==="screen256"){
        for(const s of sides){
          sheet(s,.8,252,3,133,1.55,24,0x3c5a5c);
          const P=(i,z)=>[s*2.55,s*i,z];
          strip(P(-125,9),P(125,9),P(125,19),P(-125,19),0x3d3c31);
          for(let i=-124;i<=100;i+=25)
            strip(P(i,10),P(i+16,10),P(i+23,18),P(i+7,18),tint(0xe4cf92,.74+.24*r()));
          steelplate(0,s*125,68,8,6,136,0x53686a);
        }
        for(const z of [3,133])steelplate(0,0,z,7,248,6,0x384e50);
        if(!far)for(const s of sides){
          this.rod([-3,s*120,7],[-3,0,128],1,0x697574,4);
          for(const z of [24,121])this.rod([2.5,s*112,z],[3.5,s*112,z],1.25,nickel);
        }
        return;
      }
      if(this.kind==="yardbox"){
        const paint=0x586d71,trim=0x354950;
        for(const s of sides){
          sheet(s,60,378,5,123,4,22,paint);
          for(const z of [3,125])steelplate(s*61,0,z,8,390,6,trim);
          for(const t of sides)steelplate(s*61,t*192,64,8,8,128,trim);
          steelplate(0,s*189,64,115,3,126,black);
          for(const t of sides){
            steelplate(t*28.4,s*191,64,55,2,115,tint(paint,t<0?.98:.87));
            if(far)continue;
            for(const z of [19,49,79,109]){
              steelplate(t*29,s*192,z,48,1.6,3,trim);
              steelplate(t*54,s*193,z,10,3,5,0x89715a);
            }
            for(const x of [9,41]){
              this.rod([t*x,s*194,9],[t*x,s*194,119],1.45,0xa3a49a,7);
              for(const z of [12,60,116])steelplate(t*x,s*194,z,6,4,4,steel);
              this.rod([t*x,s*195,47],[t*(x+13),s*195,45],.96,0x9c8865);
            }
          }
        }
        steelplate(0,0,123,116,388,3,0x607376);
        if(!far)for(let y=-178;y<=178;y+=16)
          steelplate(0,y,125,108,7,3,0x738182);
        return;
      }
      if(this.kind==="skipbin"){
        const c=0x715442,lip=0x50392b;
        this.profile([[0,0,0,335,104,5],[0,0,29,358,115,5],[0,0,72,392,126,5]],c,surface.metal);
        for(const s of sides){
          steelplate(0,62*s,83,394,5,24,c);
          steelplate(195*s,0,83,5,122,24,lip);
          steelplate(0,62*s,94,396,6,6,0x97684a);
          if(!far)for(let x=-157;x<176;x+=52)
            this.rod([x,s*52,3],[x,s*62,92],2.8,lip,4);
        }
        for(let i=0;i<(far?10:68);i++){
          const x=159*(2*r()-1),y=39*(2*r()-1);
          const rubble=[0x7b7770,0x855345,0x51514c,0x857562,0x3f4443][i%5];
          this.ellipsoid([x,y,73+r()*6],[13+13*r(),9+7*r(),9+6*r()],rubble,.39,surface.rock,5,3);
        }
        if(!far)for(let i=0;i<7;i++){
          const x=r()*260-130;
          this.rod([x-40,30,87],[x+35,-40*r(),91],2.2,i%2?0x93744d:0x565448,4);
        }
        return;
      }
      // Worn cast concrete with sloping sides and diagonal paint following
      // the chamfer. No free-standing decals above the bollard.
      this.profile([[0,0,0,24,128,2],[0,0,7,24,128,2],[0,0,37,12,128,2],
                    [0,0,40,9,125,1]],0x97948b,surface.rock);
      for(const s of sides){
        const P=(y,z)=>[s*(12.08-(z-7)*.2),s*y,z];
        strip(P(-60,10),P(60,10),P(60,34),P(-60,34),0x393c37,surface.rock);
        for(let i=-60;i<54;i+=24)
          strip(P(i,10),P(i+11,10),P(i+23,34),P(i+12,34),tint(0xdcb65f,.71+.26*r()),surface.rock);
        if(!far)for(let i=0;i<55;i++){
          const y=r()*114-57,z=12+21*r();
          const scratch=(t,v)=>add(P(t,v),[s*.09,0,0]);
          this.face(scratch(y,z),scratch(y+r()*4,z),scratch(y,z-r()*2),null,
                    tint(0x88857c,.58+.55*r()),surface.rock);
        }
      }
    }
    // Field hospital and equipment. Keep covered fences thin enough to lie
    // against the bare chain-link frame, and close BOTH ends of the canvas tent.
    canvasFence() {
      const n=this.far?3:18,zs=this.far?[0,52,136]:[0,8,50,53,96,129,136];
      const point=(i,j)=>[
        Math.sin(i*2.51+j*.47)*1.4+.3*Math.sin(j*1.8),256*i/n-128,zs[j]-.92*Math.sin(i/n*3.14)];
      for(let i=0;i<n;i++)for(let j=0;j<zs.length-1;j++){
        const c=zs[j]<8?0x3e4b4a:zs[j]===50||zs[j]===129?0x43504d:0x626f68;
        this.face(point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1),tint(c,.86+.16*this.r()));
      }
      for(const y of [-126,126])this.rod([0,y,0],[0,y,136],2.15,steel,5);
      if(this.far)return;
      for(const y of [-124,-81,-40,0,40,81,124]){
        for(const z of [52,132])this.rod([-2.3,y,z],[2.3,y,z],1.22,0xa1a088,6);
      }
    }
    aidTent() {
      const near=!this.far,n=near?24:3,base=0x656953,trim=0x414734,hem=0x373d31;
      const bay=i=>i*370/n-185;
      for(const s of [-1,1]){
        // Five sewn panel strips staggered over the ridge and eaves.
        const strip=i=>{
          const t=i/n*3*Math.PI,fold=Math.sin(t)**2,roll=near?Math.sin(2.16*i):0;
          return [[s*(132+roll*2),bay(i),0],[s*(128+roll),bay(i),11+roll*2],
                  [s*(128-2.7*fold+roll),bay(i),62],[s*130,bay(i),96-1.6*fold],
                  [s*68,bay(i),131-5*fold+roll],[0,bay(i),167-2.4*fold]];
        };
        for(let i=0;i<n;i++){
          const a=strip(i),b=strip(i+1);
          for(let k=0;k<a.length-1;k++){
            const c=k===0?hem:k>2?0x74775c:base;
            this.face(a[k],b[k],b[k+1],a[k+1],tint(c,.93+.1*this.r()));
          }
        }
        for(const y of near?[-185,-61.667,61.667,185]:[-185,185]){
          if(near){
            this.rod([s*133,y,2],[s*131,y,97],1.95,trim);
            this.rod([s*131,y,97],[0,y,167],1.68,trim);
            this.slab(s*132,y,7,6,6,14,hem,.6);
            this.rod([s*133,y-4,87],[s*133,y+4,87],2.3,0x877d5d);
          }
        }
        if(near){
          for(let i=0;i<n;i++){
            const a=strip(i)[3],b=strip(i+1)[3];
            this.face(add(a,[s*3,0,0]),add(b,[s*3,0,0]),add(b,[s*3,0,-5]),add(a,[s*3,0,-5]),trim);
          }
          // Fine mesh side vents partly shaded by rolled-up flaps.
          for(const y of [-122,0,122]){
            const pane=(x,l,r,z,Z,c)=>this.face([x,l,z],[x,r,z],[x,r,Z],[x,l,Z],c);
            pane(130*s,y-38,y+38,38,81,trim);
            pane(130.3*s,y-34,y+34,42,77,0x2c352e);
            for(let j=-3;j<=3;j++)pane(130.7*s,y+j*9-1,y+j*9+1,42,77,0x505649);
            this.rod([131*s,y-38,81],[131*s,y+38,81],3.7,0x858469,7);
            for(const q of [-1,1])this.rod([131*s,y+q*28-2,81],[131*s,y+q*28+2,81],4.1,trim);
          }
        }
        const gable=s*185;
        this.face([-130,gable,96],[130,gable,96],[0,gable,167],null,0x61664e);
        for(const q of [-1,1]){
          const flap=t=>[q*t*130,gable+s*(t===0?5:Math.sin(t*31)*3),0];
          const m=near?13:1;
          for(let j=0;j<m;j++){
            const a=flap(j/m),b=flap((j+1)/m);
            const upper=p=>[p[0],gable,96],seam=p=>[p[0],.9*p[1]+.1*gable,10];
            this.face(seam(a),seam(b),upper(b),upper(a),tint(j/m<.4?0x78775a:base,.9+.13*this.r()));
            this.face(a,b,seam(b),seam(a),hem);
          }
          if(near){
            this.rod([q*51,gable+s*5,0],[q*52,gable+s*3,95],1.42,trim);
            this.rod([q*129,gable+s,94],[q*52,gable+s*4,7],.56,0xb3a27b,4);
          }
        }
        this.rod([0,gable+5*s,0],[0,gable+s,96],1.8,hem,5);
        if(near){
          this.rod([-54,gable+5*s,96],[54,gable+5*s,96],4,0x85856a,7);
          for(let j=0;j<5;j++)this.rod([0,gable+s*(5.2-.62*j),11+17*j],[6,gable+s*(5.2-.62*j),13+17*j],.88,0xa99b71);
          // Painted first-aid panel, without readable lettering.
          const patch=(w,h,c,offset)=>this.face([-w,gable+s*offset,122-h],[w,gable+s*offset,122-h],
                                                   [w,gable+s*offset,122+h],[-w,gable+s*offset,122+h],c);
          patch(18,17,0xaaa88a,.4);patch(12,3.7,0x803d30,.8);patch(3.7,12,0x803d30,1);
        }
      }
    }
    // Flat slats, stringers and bands avoid a full bevel on each small plank.
    timber(x,y,z,w,d,h,color) {
      const corner=i=>[x+(i===1||i===2?1:-1)*w/2,y+(i>1?1:-1)*d/2,z];
      const top=i=>add(corner(i),[0,0,h]);
      for(let i=0;i<4;i++){
        const j=(i+1)%4;
        this.face(corner(i),corner(j),top(j),top(i),tint(color,.83));
      }
      this.face(top(0),top(1),top(2),top(3),color);
      this.face(corner(3),corner(2),corner(1),corner(0),tint(color,.6));
    }
    supplies() {
      const drums=this.kind==="waterrack",n=drums?1:10,w=drums?59:68;
      for(let j=0;j<n;j++){
        const x=this.r()*2,y=this.r()*2,z=6.4*j,c=tint(0x907051,.76+this.r()*.4);
        if(this.far){
          this.timber(x,y,z,w,62,6.4,c);
          continue;
        }
        for(const k of [-1,0,1]){
          this.timber(x,y+k*27,z,w,7.5,1.1,c);
          this.timber(x+k*(w/2-3),y,z+1.1,4.2,61,4.05,tint(c,.77));
        }
        for(let k=-3;k<=3;k++){
          const u=y+9*k,loss=this.r()**4*5,grain=tint(c,.83+this.r()*.37);
          this.timber(x+loss/2,u,z+5.15,w-loss,7.86,1.25,grain);
          if(!drums&&loss>.25){
            const L=x+loss-w/2,Z=z+6.43;
            this.face([L,u-3,Z],[L,u-1,Z],[L+6+loss,u-1.5,Z],null,tint(grain,.49));
            this.face([L,u,Z],[L,u+3,Z],[L+5,u+1.7,Z],null,tint(grain,1.21));
          }
          if(j===n-1&&!drums)for(const a of [-1,0,1]){
            const p=x+a*(w/2-3)-Math.min(0,a)*loss;
            this.face([p-.4,u-.4,64.07],[p+.4,u-.4,64.07],[p+.4,u+.4,64.07],[p-.4,u+.4,64.07],steel);
          }
        }
      }
      if(!drums)return;
      for(const x of [-14,14])for(const y of [-15,15]){
        const c=tint(0x3d627b,.86+.18*this.r()),rim=0x253f53;
        this.ring([x,y,6.4],[x,y,50],13.7,13.7,c,0,this.far?8:16,true);
        if(this.far)continue;
        for(const z of [7,17,38,49])this.ring([x,y,z],[x,y,z+1.5],14.2,14.3,z>=38?rim:0x2b4a61,0,16,true);
        this.rod([x+6,y-6,50],[x+6,y-6,51.4],2.14,0xb8b6a0,9);
        for(let j=-1;j<=0;j++){
          const label=(k,z)=>[x+Math.sin(k*Math.PI/8)*13.8,y-Math.cos(k*Math.PI/8)*13.8,z];
          this.face(label(j,21),label(j+1,21),label(j+1,32),label(j,32),0xb9b292);
        }
      }
    }
    tire(x,y,r,w,side) {
      const n=this.far?8:16;
      const disk=(a,b,R,T,c,material=0)=>this.ring([x+a*side,y,r],[x+b*side,y,r],R,T,c,material,n,true);
      disk(-w/2,w/2,r,r,0x262724);
      disk(w/2,w/2+1.1,r*.85,r*.69,0x1c1d1d);
      disk(w/2+1.1,w/2+1.68,r*.5,r*.46,0x797666,surface.metal);
      if(this.far)return;
      disk(w/2+1.68,w/2+2.23,r*.26,r*.24,steel,surface.metal);
      for(let i=0;i<8;i++){
        const a=TAU*i/8,p=[x+side*(w/2+1.68),y+Math.cos(a)*r*.36,r+Math.sin(a)*r*.36];
        this.rod(p,add(p,[side*.35,0,0]),.78,black,4);
      }
    }
    radioTrailer() {
      const near=!this.far,frame=0x3e443d,casing=0x6c7158;
      this.slab(0,-6,20,57,104,7,frame,2);
      this.profile([[0,-9,23,52,92,2],[0,-9,60,52,92,2],[0,-9,67,45,82,3]],casing);
      this.rod([0,36,19],[0,86,19],2.7,frame,6);
      this.slab(0,78,11,3,3,19,steel);
      for(const side of [-1,1]){
        const s=side;
        this.tire(29*s,-6,14,10,s);
        this.rod([s*22,30,20],[0,78,19],2,frame,5);
        if(!near)continue;
        this.slab(31*s,-6,32,11,40,3,frame,1);
        this.slab(26*s,-9,48,1,63,19,0x292f2c);
        for(let i=0;i<7;i++)this.slab(27*s,-9,40+2.6*i,1.2,62,.8,0x575f54);
        this.slab(s*22,-56,29,5,2,4,0x943c29,.56);
      }
      // A recessed service face with a physical filler mouth at (4,-60,55).
      // Leave the standing mat and the passage on its right unobstructed.
      const enamel=0x777768, lips=0x495047, charcoal=0x232427, M=surface.metal;
      const sheet=(x,y,z,w,h,d,c,bevel=.28)=>this.slab(x,y,z,w,h,d,c,bevel,M);
      const disc=(x,y,z,r0,r1,depth,c,n=12)=>this.ring([x,y,z],[x,y-depth,z],r0,r1,c,M,n,true);
      sheet(0,-55.28,42,48,.92,36,lips);
      sheet(0,-55.85,42,46,.65,34,enamel);
      sheet(0,-56.24,24.8,44,1.3,2.4,0x42443c);
      sheet(-13,-56.1,46.5,16,1.1,21,0x272d29);
      disc(4,-56.2,55,7.35,6.95,1.2,charcoal);
      disc(4,-57.45,55,5.8,5.8,2,0x796f58);
      disc(4,-59.5,55,6.1,6.1,.64,0x9b9479,16);
      disc(4,-60.18,55,4.95,4.95,.1,0x191b1a,16);
      if(near){
        for(const s of [-1,1]){
          // Feet, clamps and gussets to anchor the frame on the grass.
          sheet(24*s,-46,11.8,3.2,4.5,18,steel);
          sheet(24*s,-46,.27,7.3,8.3,2.25,0x3e403a,.9);
          this.rod([s*24,-46,4],[s*20,-30,17],.95,0x4c4d40);
          sheet(24*s,-46,13,4,5.25,3.3,0x746848);
          sheet(23.4*s,-55.83,41.8,1.1,1.01,35,0x393d36);
          for(const z of [26.4,56.7])disc(21.8*s,-56.25,z,.72,.69,.74,0x4b4941,6);
          sheet(26.6*s,-35,44.5,2.8,4.3,11,0x403d34);
          sheet(27.8*s,-35,46,1.2,2.3,8,0x958d75);
          sheet(26*s,-9,36,1.6,74,1.5,0x393e36);
          sheet(26*s,-9,58.6,1.7,74,1.2,0x444941);
          sheet(31*s,-6,34,12.2,41,1.1,0x585942);
          for(const j of [-1,1])this.rod([31*s,-6+j*20,33],[31*s,-6+j*25,27],.8,frame);
        }
        // Twin dial bezels with distinct needles and covered sockets.
        for(const [x,a] of [[-16.5,.4],[-9.7,2.1]]){
          disc(x,-56.7,51.5,3,2.94,.6,0x716b60);
          disc(x,-57.35,51.5,2.57,2.57,.18,0xbbb69a);
          this.rod([x,-57.62,51.5],[x+Math.cos(a)*2.05,-57.62,51.5+Math.sin(a)*2.05],.22,charcoal,5);
          disc(x,-56.71,43.3,2.52,2.41,.7,0x6d7061);
          disc(x,-57.45,43.3,1.92,1.94,.6,0x1e211e);
        }
        sheet(-13,-56.88,38.3,11,.82,.91,0x554536);
        sheet(-16,-57.35,38.3,3,.32,.96,0x9a3e2b);
        for(const [x,z,w,h,count] of [[13.9,37.5,13,14,6],[-13.4,30.6,13,7,3]]){
          sheet(x,-56.43,z,w,.61,h,charcoal);
          for(let i=0;i<count;i++)sheet(x,-56.85,z+h/2-(i+.56)*h/count,w+.4,1.15,.82,0x646553);
        }
        sheet(16.2,-56.35,52.5,8.4,.49,5.9,0x9b8758);
        sheet(16.2,-56.61,54.2,8.3,.14,1,0x3c3830);
        for(const h of [50.9,51.9,52.8])sheet(15.8,-56.65,h,5.8,.12,.23,0x4b4233);
        // The hanging cap and its tether are deliberately offset from use.
        const cord=[[.3,-59,50],[.1,-59,44],[1,-58,39],[3,-59,36],[5,-59,36.4]];
        for(let j=1;j<cord.length;j++)this.rod(cord[j-1],cord[j],.34,black,5);
        disc(4.13,-56.67,34.6,4.6,4.4,3.2,0x302e29);
        this.rod([1.2,-60.25,35.9],[6.8,-60.25,33.5],.81,0x484639,6);
        for(let j=0;j<7;j++){
          const a=j*2*Math.PI/7;
          disc(4+6.3*Math.cos(a),-57.49,55+6.3*Math.sin(a),.47,.42,.46,0x928a78,5);
        }
        sheet(0,-32,67.25,32,28,1.3,0x5e6155,1);
        for(let j=-3;j<=3;j++)sheet(0,-32+3.3*j,68,27,1.3,.6,0x343831);
        for(const x of [-14,14])this.rod([x,-10,66],[x,-10,72],.94,lips);
        this.rod([-14,-10,72],[14,-10,72],1.1,0x706d5c);
      }
      // Three telescoping stages, retaining collars, draped feeder cable.
      this.rod([-5,20,66],[-5,20,156],4.5,frame);
      this.rod([-5,20,156],[-5,20,245],3.25,steel);
      this.rod([-5,20,245],[-5,20,322],2.1,nickel);
      for(const z of [156,245,313])this.rod([-5,20,z-2],[-5,20,z+2],z===156?5.7:4,0x343736);
      if(near){
        for(let i=0;i<18;i++){
          const point=k=>k===18?[-5,20,311]:[-5-9*Math.sin(k*.99),19-9*Math.cos(k*.99),67+13.5*k];
          this.rod(point(i),point(i+1),.58,black,4);
        }
      }
      this.rod([-34,20,303],[38,20,303],1.7,steel);
      this.rod([-5,-22,288],[-5,48,288],1.7,steel);
      for(const s of [-1,1]){
        const x=2+s*29;
        this.slab(x,20,311,17,15,26,0x414843,2);
        this.slab(x,11,311,14,3,21,0xc2b894,1);
        this.rod([-5,s*36+13,235],[-5,s*36+13,308],1.23,steel);
      }
    }
    fieldTruck() {
      // Longitudinal axis Y. The rear bed includes tied crates, while the
      // split windscreen tilts back from the leading edge of the cab.
      const near=!this.far,olive=0x69694f,trim=0x414838,glass=0x283739;
      this.slab(0,-10,21,87,211,10,black,3);
      this.profile([[0,-11,26,101,216,4],[0,-11,46,113,218,5],[0,-11,52,106,211,5]],olive);
      this.profile([[0,-9,52,103,103,2],[0,-19,83,95,81,2]],glass,surface.glass);
      this.slab(0,-19,85,101,86,5,trim,3);
      this.slab(0,98,24,118,11,9,trim);
      this.slab(0,-124,24,108,10,8,trim);
      this.slab(0,98,40,65,4,18,black);
      this.slab(0,63,53,53,49,4,trim,1);
      this.rod([-47,-105,49],[-48,-107,124],.84,steel,4);
      for(const s of [-1,1]){
        for(const y of [-84,78])this.tire(s*52,y,19,16,s);
        this.slab(s*56,1,26,10,103,4,trim);
        this.slab(s*53,-89,58,4,60,17,olive);
        this.slab(s*25,-89,63,45,50,24,s===1?0x625c45:0x394b44,2);
        this.rod([s*44,96,40],[s*44,101,40],6.3,0xc9bb94,10);
        this.rod([s*52,34,56],[s*71,31,58],1.42,trim,5);
        this.slab(s*71,31,59,10,4,16,black,1.5);
        if(!near)continue;
        this.slab(s*71,28.8,59,8,1.7,14,0x768989,1,surface.glass);
        this.slab(s*46,-120,40,10,2,6,0x7e3620,.8);
        this.slab(s*56,-11,50,2,97,4,trim);
        for(const y of [-60,-17])this.rod([s*52,y,51],[s*47,y,84],2.35,olive,5);
        this.rod([s*50,42,51],[s*47,21,84],2.34,olive,5);
        for(const y of [-42,1]){
          this.slab(s*56.5,y,45,2,9,2,black,.46);
          this.slab(s*56,y+23,41,1.5,1,13,trim,.32);
        }
        for(const t of [-1,1]){
          this.slab(s*25+t*13,-89,75,3,51,2,0x968663,.42);
          this.slab(s*25+t*13,-114,62,3,2,26,0x968663,.42);
        }
        this.slab(s*53,97,46,6,3,4,0xc18943);
        for(const y of [-84,78])this.slab(s*55,y,42,17,51,4,trim,2);
      }
      this.rod([0,42,51],[0,21,84],1.85,olive,5);
      if(near){
        for(let i=-4;i<=4;i++)this.slab(i*7,100,40,2.2,2,18,olive,.5);
        for(let i=-6;i<=6;i++)this.slab(0,64+i*3.12,55,48,1.5,1.3,black,.4);
        this.slab(0,-118,58,104,6,18,olive);
      }
    }
    bagsOfSand() {
      const b=this.name==="sandbagB",cloth=b?0x797762:0x89795e;
      for(let row=0;row<5;row++)for(let j=-1;j<=1;j++){
        const sign=b?-1:1,x=this.r()*4-2,y=j*44+sign*(row%2)*10,z=5+row*8.8;
        const tone=tint(cloth,.8+.25*this.r());
        if(this.far){
          this.profile([[x,y,z-5,25,41,7],[x,y,z+5,27,45,8]],tone);
          continue;
        }
        // Compress the contact faces and pinch the gathered ends. The two
        // continuous side seams bunch up differently on each sack.
        const bias=this.r()*3-1.5,N=12;
        let prev;
        for(const [dy,r,h] of [[-23,5,1],[-19,12,4],[-11,14,5.3],[2,15,5.7],[15,14,5],[21,10,3],[24,5,1]]){
          const section=[];
          for(let i=0;i<N;i++){
            const a=i*TAU/N,t=Math.cos(a),u=Math.sin(a);
            const offset=bias*dy/24;
            section.push([x+offset+Math.sign(t)*Math.pow(Math.abs(t),.68)*(r+this.r()*1.3),
                          y+dy+this.r()*1.6,z+Math.sign(u)*Math.pow(Math.abs(u),.72)*h+this.r()-.5]);
          }
          if(prev){
            for(let i=0;i<N;i++){
              const k=(i+1)%N;
              this.face(prev[i],section[i],section[k],prev[k],tint(tone,.9+.14*this.r()));
              if(i===0||i===6){
                const edge=p=>add(p,[i===0?.78:-.78,0,.6]);
                this.face(prev[i],section[i],edge(section[i]),edge(prev[i]),tint(tone,.63));
              }
            }
          }
          if(Math.abs(dy)>22){
            for(let k=1;k<N-1;k++)this.face(section[0],section[k],section[k+1],null,tint(tone,.68));
          }
          prev=section;
        }
      }
    }
    sealedBag() {
      const version=this.name.charCodeAt(this.name.length-1)%5;
      const color=[0x494b41,0x434941,0x50524e,0x383e3b,0x4b534f][version];
      const rows=[[-39,6,2],[-35,9,10],[-30,10,13],[-22,10,10],[-17,15,14],[-11,15,15],
                  [-4,14,13],[6,13,14],[16,12,11],[27,11,8],[34,10,9],[41,9,8],[44,6,1]];
      let prev;
      for(const [i,[x,w,h]] of rows.entries()){
        const y=Math.sin(i*.6+version)*1.9,peak=h+Math.sin(i*3+version);
        const ring=[[0,0],[-w,.6],[-w*.86,peak*.65],[-w*.5,peak*.92],[0,peak],
                    [w*.45,peak*.89],[w*.9,peak*.57],[w,.6]].map(([Y,Z])=>[x,y+Y,Z]);
        if(prev){
          for(let j=0;j<ring.length;j++){
            const k=(j+1)%ring.length;
            this.face(prev[j],ring[j],ring[k],prev[k],tint(color,.84+.2*this.r()));
          }
          if(!this.far){
            const a=add(prev[4],[0,0,.28]),b=add(ring[4],[0,0,.28]);
            this.face(a,b,add(b,[0,.96,0]),add(a,[0,.96,0]),0x1e2422);
            if(i===5||i===9){
              for(const j of [1,7]){
                const sign=j===1?-1:1;
                const loop=p=>add(p,[0,3*sign,1.4]);
                const a=prev[j],b=ring[j];
                this.rod(a,loop(a),.57,0x212524,4);
                this.rod(loop(a),loop(b),.57,0x212524,4);
                this.rod(loop(b),b,.57,0x212524,4);
              }
            }
            if(i===3)this.face(add(prev[4],[0,-1,.4]),add(ring[4],[0,-1,.4]),
                                 add(ring[4],[0,-5,-.32]),add(prev[4],[0,-5,-.32]),0xa4997a);
          }
        }
        prev=ring;
      }
    }
    // These meshes are built in local axes. Their origins are fitted once
    // by stock[] above, including off-centre hinges and ceiling attachments.
    serviceFitout() {
      const k=this.kind,m=surface.metal,s=[-1,1];
      const B=(...a)=>this.slab(...a),R=(...a)=>this.rod(...a);
      const paint=0x626e6c,red=0x903832,pale=0xcac6b4;
      if(k==="serviceFrame"){
        // Hinge at y=0, latch at y=56. Keep the full 112 HU opening.
        for(const y of [-2.5,58.5]){
          B(0,y,56,9.95,5,112,steel,.4,m);
          B(4.8,y,56,.4,4.5,112,paint,.15,m);
          B(-4.8,y,56,.4,4.5,112,paint,.15,m);
        }
        B(0,28,114.5,10,66,5,paint,.3,m);
        B(4.75,28,113,.5,56,1.3,black,.14,m);
      } else if(k==="hoseReel"){
        // Wall cabinet. A hose reel behind a narrow retaining frame, with
        // the standpipe, valve and nozzle in the compartment below.
        B(-4,0,0,2,51,83,red,1,m);
        B(-2.8,0,8,.6,46,58,0x302f2c,.2);
        for(const y of s) B(0,y*24,0,10,4,84,red,.6,m);
        for(const z of [-40,-20,40]) B(0,0,z,10,45,4,red,.5,m);
        for(let i=0;i<5;i++){
          const r=18.8-i*2.55;
          this.ring([-.8,0,10],[2.4,0,10],r,r,i%2?0x9e8f73:0xc8b899,0,16);
          for(let j=0;j<16;j++){
            const p=(u,v)=>[2.4,v*Math.sin(TAU*u/16),10+v*Math.cos(TAU*u/16)];
            this.face(p(j,r),p(j+1,r),p(j+1,r-2.25),p(j,r-2.25),i%2?0xb0a48d:0xc9bea7);
          }
        }
        R([-3,0,10],[3,0,10],5.6,red,12);
        for(let j=0;j<3;j++)R([3,0,10],[3,19*Math.cos(TAU*j/3),10+19*Math.sin(TAU*j/3)],.98,steel);
        R([0,-14,-39],[0,-14,-23],3.3,0x977e4f);
        R([0,-14,-27],[0,10,-27],2.4,nickel);
        R([0,10,-27],[0,17,-34],2.1,black);
        B(5,20,8,1.5,2,10,nickel,.3,m);
      } else if(k==="fuseCabinet"){
        B(-1,0,0,23,30,49,0x555e57,1,m);
        B(10.7,0,0,1.9,28,45,0x778179,.6,m);
        B(0,0,24.5,25.8,31,1.2,paint,.3,m);
        B(11.8,-11,0,1.8,2.3,7,black,.4,m);
        for(let i=0;i<5;i++) B(11.83,0,i*1.68-17,.48,19,.79,0x2b3634,.2,m);
        for(const z of [-15,15]) B(10.9,14,z,1.8,1.5,5,steel,.35,m);
        this.face([11.81,-6,3],[11.81,6,3],[11.81,0,13],null,0xd5ad4e);
        this.face([11.89,-1,10],[11.89,2.4,10],[11.89,-1,5],null,black);
      } else if(k==="compressor"){
        B(0,0,23,65,30,40,0xb0b1a9,2,m);
        for(const x of [-22,23])B(x,0,1.7,8,26,3.4,steel,.5,m);
        B(0,0,44,67,31,2,0x9a9f94,.8,m);
        this.ring([-10,-15.1,23],[-10,-16.3,23],17,17,black,m,18,true);
        R([-10,-16.4,23],[-10,-17.1,23],4.4,nickel,12);
        for(let j=0;j<7;j++){
          const a=TAU*j/7,P=(r,t)=>[-10+Math.sin(t)*r,-16.5,23+Math.cos(t)*r];
          this.face(P(3,a),P(14,a-.18),P(15,a+.34),P(5,a+.31),0x545b55,m);
        }
        for(let z=-14;z<15;z+=4){
          const d=Math.sqrt(276-z*z);
          R([-10-d,-17,23+z],[-10+d,-17,23+z],.48,0x929994,4);
        }
        B(19,-15.4,23,17,1,34,0x89918e,.3);
        for(let j=0;j<8;j++)B(19,-16,14+2*j,13,.5,.88,steel,.12);
      } else if(k==="fallenTree"){
        const trunk=[[14,-24,2],[7,54,12],[-13,126,10],[12,211,19],[8,271,30],[-10,318,35]];
        for(let j=1;j<trunk.length;j++)
          this.ring(trunk[j-1],trunk[j],18-j*2,15-j*2,0x5f5345,surface.bark,8,true);
        for(let j=0;j<11;j++){
          const i=1+j%4,t=j%2?1:-1,a=trunk[i];
          const q=add(a,[t*(28+29*this.r()),32*this.r(),13+10*this.r()]);
          this.ring(a,q,8-i,4,0x635844,surface.bark,6);
          for(const v of s){
            const tip=add(q,[t*(32+53*this.r()),v*(20+41*this.r()),this.r()*47-20]);
            this.ring(q,tip,4,1.1,0x564939,surface.bark,5,true);
          }
        }
      } else if(k==="flowerTub"){
        this.ring([0,0,0],[0,0,28],16,21,0x865336,0,13,true);
        for(const z of [4,22,27]) this.ring([0,0,z],[0,0,z+2],17+z*.175,17.4+z*.175,0x493f38,m,13);
        this.ring([0,0,28],[0,0,28.3],19,19,0x3b312a,0,12,true);
        for(let i=0;i<15;i++){
          const a=i*2.4,p=pol(a,10+Math.sin(a*3)*5,27);
          const q=add(p,pol(a,9,15+12*this.r()));
          R(p,q,.6,0x657047,4);
          this.spray(add(p,pol(a,6,9)),a+1,15,22,.48,0x656e42,i%4);
          if(i%3) this.ellipsoid(q,[4,4,3],i%2?0xb79044:0x995649,.13,0,6,3);
        }
      }
    }
    loadout() {
      const k=this.kind,m=surface.metal,s=[-1,1],B=(...a)=>this.slab(...a),R=(...a)=>this.rod(...a);
      const ring=(z,Z,r,R,c)=>this.ring([0,0,z],[0,0,Z],r,R,c,0,16,true);
      if(k==="singlePallet"){
        // Open fork pockets and offset nails. Top faces are at +6.55 HU.
        for(const x of [-21,0,21]){
          this.timber(x,0,0,6,56,1.15,0x77563b);
          this.timber(x,0,1.15,4,55,4,0x75553f);
        }
        for(let j=-3;j<=3;j++){
          this.timber(0,j*8,5.15,48.6,7.25,1.4,tint(0xa37b53,.85+.25*this.r()));
          for(const x of [-21,0,21]){
            const y=j*8+.5;
            this.face([x-.36,y-.5,6.56],[x+.3,y-.5,6.56],[x+.3,y+.4,6.56],[x-.36,y+.4,6.56],steel);
          }
        }
      } else if(k==="trafficDrum"){
        ring(0,4,18.5,18.5,0x292c2c);
        ring(4,8,17.5,15,0x383a38);
        for(let j=0;j<6;j++){
          const z=8+j*7.6,r=15-j*.94;
          ring(z,z+7.6,r,r-.74,j===2||j===4?0xd3cdb1:0xcf5629);
        }
        for(const x of s)B(x*4,0,54.5,2,4,3.6,0xc35d29);
        B(0,0,56,10,4,1.5,0xe17e38);
      } else if(k==="waterDrum"){
        ring(0,2.4,13,13.8,0x263e52);
        ring(2.4,42.4,13.8,13.8,0x385f7e);
        for(const z of [1,12,33,42]) ring(z,z+1.5,14.3,14.3,0x28475f);
        ring(43.5,44,13.6,13.3,0x47728b);
        R([6,5,44],[6,5,45],2,0xb7b4a6,10);
        for(let j=0;j<3;j++){
          const P=(u,z)=>pol((u+2)*TAU/16,13.92,z);
          this.face(P(j,18),P(j+1,18),P(j+1,28),P(j,28),0xbab8a8);
        }
      } else if(k==="waterJug"){
        this.profile([[-1,0,0,15,11,2],[-1,0,2,16,12,3],[-1,0,10,16,12,3],
                      [-1.5,0,13,13,9,2]],0xb8c6c5,surface.glass);
        R([-4,0,12],[-4,0,14],3,0xb0bfbe);
        R([-4,0,14],[-4,0,15],3.4,0x285e7c,10);
        R([5,0,10],[10,0,10],1.25,nickel);
        R([10,0,10],[10,0,4],1.25,nickel);
        R([10,0,4],[5,0,4],1.25,nickel);
        B(-2,-5.95,6,9,.24,5,0x5689a0,.12);
      } else if(k==="produceBin"){
        const c=0x3c6258;
        B(0,0,.7,17,25,1.4,c,.6);
        for(const z of [3,8,12,14.5])for(const v of s){
          B(8.5*v,0,z,1,26,1.2,c,.24);
          B(0,12.5*v,z,17,1,1.2,c,.24);
        }
        for(const v of s){
          for(let i=-3;i<=3;i++)B(v*8.25,i*4,7,1,1,14,0x436960,.2);
          for(let i=-1;i<=1;i++)B(i*4,v*12.25,6,.9,1,11,c,.18);
        }
      } else if(k==="woodChest"){
        this.timber(0,0,0,37,37,39,0x815c3a);
        for(const j of s){
          for(const z of [3,35])this.timber(0,j*19,z,40,2,4,0xac8055);
          for(const i of s)this.timber(i*18,j*19,0,4,2.2,39,0xa4784b);
          for(let x=-14;x<15;x+=6)B(x,j*18.65,21,.6,.3,27,0x503822,.08);
          B(j*14,0,39.4,2.1,40,.8,steel,.12,m);
          B(j*19.2,0,20,1.6,39,33,0x93683f,.6);
        }
        B(5,-18.97,19,11,.35,7,0xc6b99d,.12);
      } else if(k==="roadCase"||k==="splitCase"){
        const split=k==="splitCase",h=split?55:30,y=this.name==="roller32"?15:31;
        const box=(x,z,w,d,H)=>{
          B(x,0,z+H/2,w,d,H,0x2e3437,1);
          for(const Z of [z+1,z+H*.78,z+H-1]) B(x,0,Z,w+1,d+1,1.6,0x919794,.6,m);
          for(const i of s)for(const j of s)
            R([x+i*w/2,j*d/2,z],[x+i*w/2,j*d/2,z+H],.98,steel,5);
          for(const j of s){
            B(x+w/2+.4,j*d*.26,z+H*.74,1,4,6,nickel,.35,m);
            B(x+w/2+1,j*d*.26,z+H*.74,1,2.5,2,black,.25);
          }
        };
        box(0,5,30,y*2,h);
        if(split){
          box(29,5,24,y*2,h*.78);
          for(const z of [17,32])B(41.5,0,z,1,42,6,black,.4);
        }
        for(const x of (split?[-11,11,36]:[-11,11]))for(const j of s){
          const v=(y-4)*j;
          B(x,v,4,4,5,3,steel,.35,m);
          R([x-1.3,v,2.5],[x+1.3,v,2.5],2.5,black,10);
        }
        B(15.7,0,5+h*.38,1,12,6,black,.25);
        R([16.5,-5,5+h*.38],[16.5,5,5+h*.38],.73,nickel);
      }
    }
    stageKit(){
      const k=this.kind,m=surface.metal,s=[-1,1],B=(...a)=>this.slab(...a),R=(...a)=>this.rod(...a);
      const lamp=surface.light,bulb=0xffefbf,orange=0xcd812f;
      if(k==="trussLamp"){
        // The clamp is 3 HU forward of the pivot. It sits on the underside
        // of the rail even after the fixtures are turned through 90 degrees.
        B(2.93,0,-.98,1,3,1.96,nickel,.18,m);
        R([2.93,0,-1.6],[-1.75,0,-5.25],.79,steel);
        R([-1.75,-6.3,-5.25],[-1.75,6.3,-5.25],.69,steel);
        for(const j of s){
          R([-1.75,6.3*j,-5.25],[-1.75,6.3*j,-13.4],.68,steel);
          R([-1.75,5.2*j,-13.4],[-1.75,7.1*j,-13.4],1.4,nickel);
        }
        const a=[-5.66,0,-10.8],b=[1.74,0,-16.7],c=[2.37,0,-17.2];
        this.ring(a,b,5.7,6.18,black,m,12,true);
        this.ring(b,c,6.18,6.18,steel,m,12,true);
        this.ring(c,[2.51,0,-17.32],4.98,4.98,bulb,lamp,12,true);
      } else if(k==="batteryLamp"){
        B(0,-7,3.5,14,22,7,0x333a36,1.2,m);
        B(0,-7,7,15,24,1.5,orange,.8,m);
        B(0,-7,7.9,10,17,.5,0x44453e,.22);
        for(const j of s){
          R([j*5,-13,7],[j*5,-13,12],.72,black);
          R([j*6,1,3],[j*6,15,1],.85,steel);
          R([j*6,15,1],[j*6,15,7],.85,nickel);
        }
        R([-5,-13,12],[5,-13,12],.9,black);
        B(0,15,7,12,7,10,orange,1,m);
        B(0,19,7,11,1.1,9,black,.6,m);
        B(0,19.75,7,9,.5,7,bulb,.4,lamp);
        R([7,-2,5],[11,7,1],.55,black);R([11,7,1],[5,13,5],.55,black);
      } else if(k==="wallLamp"){
        B(-3.2,0,0,1.3,7,17,steel,.6,m);
        B(-.6,0,0,4.5,8.5,15,0xd5c7a8,1.5,lamp);
        for(const z of [-8.4,8.4])B(-.4,0,z,6.7,11,3,steel,.87,m);
        for(const j of s)R([2,3.2*j,-8],[2,3.2*j,8],.49,steel);
        for(const z of [-4,1,6])R([2,-4,z],[2,4,z],.43,steel,4);
      } else if(k==="siteLamp"){
        for(let j=0;j<3;j++){
          const a=TAU*j/3,u=pol(a,21,1);
          R([0,0,29],u,1.3,orange);
          R([0,0,10],pol(a,13,11.6),.74,steel);
          R(u,add(u,[0,0,2]),1.8,black);
        }
        R([0,0,9],[0,0,51],1.65,steel);
        R([0,0,51],[0,0,66],1.1,nickel);
        B(0,0,66,3,38,3,orange,.43,m);
        for(const j of s){
          R([0,11*j,65],[0,11*j,75],1.3,steel);
          B(0,11*j,77,9,18,15,orange,1,m);
          B(5,11*j,77,1,16.4,13.2,black,.47);
          B(5.7,11*j,77,.6,14,11,bulb,.37,lamp);
          for(const z of [74,79])R([6.2,11*j-8,z],[6.2,11*j+8,z],.42,steel,4);
        }
      } else if(k==="towGenerator"){
        // The towing eye and stand are at the short, single-axle end.
        for(const j of s){
          R([-52,0,12],[-12,22*j,15],2.3,steel);
          R([4,18*j,11],[4,29*j,11],11,black,14);
          R([4,29*j,11],[4,30*j,11],6.4,0xa69f8a,12);
          R([4,30*j,11],[4,31*j,11],2.7,steel,8);
          B(4,25*j,24,32,11,3,steel,.8,m);
        }
        R([-39,0,1],[-39,0,14],1.7,nickel);
        B(-39,0,1,8,7,2,steel,.4);
        R([-54,0,12],[-50,0,12],2.6,nickel);
        B(0,0,16,61,40,6,steel,1,m);
        B(0,0,37,58,39,38,0x7b8271,1.5,m);
        B(0,0,56,61,42,2.7,0x61685e,1,m);
        for(const j of s){
          B(7,19.6*j,36,38,1,30,0x8b9180,.45,m);
          B(18,20.5*j,37,2.3,1.5,6,black,.24);
          for(let n=0;n<9;n++) B(-20,j*20,26+2.5*n,12,1,1.2,steel,.2,m);
        }
        R([17,-7,56],[17,-7,66],2.1,black);
        B(17,-7,66.7,6,6,1,nickel,.35,m);
        B(29.2,0,38,1,28,16,black,.5);
        for(const y of [-9,-3,3,9])R([29,y,39],[30.4,y,39],1.85,nickel);
      } else if(k==="micStand"){
        for(let i=0;i<3;i++)R([0,0,5],pol(TAU*i/3-.52,8,.5),.56,steel);
        R([0,0,3],[0,0,34],.78,black);
        R([0,0,34],[0,0,54],.46,nickel);
        R([0,0,32],[0,0,35],1,steel);
        R([-3,0,53],[2.7,0,55],1.05,black);
        this.ellipsoid([3.1,0,55.3],[1.9,1.7,1.7],nickel,.04,m,8,4);
        R([-2.6,0,53],[-1.7,-1.5,47],.22,black,4);
        R([-1.7,-1.5,47],[0,0,34],.22,black,4);
      } else if(k==="wedge"){
        // Sloped baffle on a closed floor monitor.
        const pts=[[-13,0],[9,0],[9,5],[-6,16],[-13,16]];
        const p=(j,y)=>[pts[j][0],y,pts[j][1]];
        for(let j=0;j<5;j++){
          const i=(j+1)%5;
          this.face(p(j,-16),p(j,16),p(i,16),p(i,-16),j===2?steel:black,m);
        }
        for(let j=1;j<4;j++){
          this.face(p(0,-16),p(j,-16),p(j+1,-16),null,black);
          this.face(p(0,16),p(j+1,16),p(j,16),null,black);
        }
        R([1,-6,10.9],[1.6,-6,11.7],6.75,black,14);
        R([1.6,-6,11.7],[1.87,-6,12.07],2.15,steel,10);
        R([1,8,10.9],[1.6,8,11.7],3.4,black,10);
        for(const x of [-10,7])for(const y of s)B(x,12*y,.2,3,2,1.4,steel,.2);
      } else if(k==="foldedTable"){
        B(-.49,0,18,1.2,87,36,0x9b9078,.41);
        for(const j of s) {
          B(.07,41*j,18,.63,2.7,35,steel,.12);
          for(const z of [5,31])R([.56,38*j,z],[.56,8*j,z],.51,nickel);
          R([.56,8*j,5],[.56,8*j,31],.51,nickel);
          R([.42,36*j,5],[.42,15*j,15],.38,steel);
        }
      }
    }
    storeKit(){
      const k=this.kind,m=surface.metal,s=[-1,1],B=(...a)=>this.slab(...a),R=(...a)=>this.rod(...a);
      const cream=0xb8b6a5,teal=0x486964,ink=0x394b58,rust=0x92483e;
      if(k==="coffeeTable"){
        for(const i of s)for(const j of s){
          B(i*13.4,j*29,11.3,3.2,3.5,22.6,0x64432f,.56);
          B(i*13.4,j*29,1.6,3.4,3.7,3.2,steel,.44,m);
        }
        B(0,0,6,28,59,1.3,0x8a6444,.68);
        B(0,0,20,30,61,3,0x725139,.82);
        B(0,0,22.8,32.5,65,2.6,0x966a43,2.2);
        B(0,0,24.19,28,60,.17,0x5f6c67,1.8,surface.glass);
      } else if(k==="trestle"){
        B(0,0,38,41,94,3.8,0x937552,1.1);
        for(const j of s){
          B(0,j*37,33,39,5,6,0x5b554b,.58,m);
          for(const x of [-16,16]){
            R([x,j*40,1],[x*.83,j*37,34],1.64,steel);
            B(x,j*40,1,4.4,6,2,black,.4);
          }
          R([-16,j*39,9],[16,j*39,9],1.2,steel);
          R([0,j*39,9],[0,j*19,35],1.25,steel);
        }
        R([0,-39,9],[0,39,9],1.3,steel);
      } else if(k==="utilityCart"){
        // A pair of solid stainless pans, distinct from the wire shop cart.
        for(const i of s)for(const j of s){
          const x=i*14,y=j*9;
          R([x,y,4],[x,y,35],.98,nickel);
          R([x,y-1.1,2.8],[x,y+1.1,2.8],2.8,black,9);
          R([x,y-1.3,2.8],[x,y+1.3,2.8],1.3,steel,7);
        }
        for(const z of [8,33]){
          B(0,0,z,33,22,1.7,nickel,.85,m);
          for(const i of s) {
            B(0,10.5*i,z+1.7,33,1,2.8,steel,.26,m);
            B(16*i,0,z+1.7,1,21,2.8,steel,.26,m);
          }
        }
        for(const y of [-9,9]) R([14,y,34],[20,y,39.5],1,nickel);
        R([20,-9,39.5],[20,9,39.5],1.24,teal);
      } else if(k==="counterStool"){
        for(const x of s) for(const y of s)
          R([x*7,y*7,0],[x*5.8,y*5.8,29],1.12,steel);
        for(let i=0;i<12;i++)R(pol(i*TAU/12,9.55,10),pol((i+1)*TAU/12,9.55,10),.55,nickel,4);
        R([0,0,28],[0,0,30],10,steel,14);
        this.ring([0,0,30],[0,0,33],10.6,10,0x925b38,0,14,true);
      } else if(k==="merchShelf"){
        const tall=this.name==="marketShelf",w=tall?21:17,h=tall?92:48;
        B(-w/2+.5,0,h/2,1,71,h,0x747870,.18);
        for(const j of s)B(-w/2+2,35*j,h/2,3,1.9,h,steel,.21,m);
        for(const z of tall?[5,26,47,68,90]:[5,26,47]){
          B(0,0,z,w,72,1.6,0xaca99a,.36,m);
          B(w/2,0,z,.98,72,2.6,teal,.28,m);
          for(const j of s)
            this.face([-w/2,34*j,z-8],[w/2-1,34*j,z-1],[-w/2,34*j,z-1],null,steel);
        }
        B(0,0,2,w-2,71,4,0x5a625c,.68,m);
      } else if(k==="newsRack"){
        B(0,0,2,24,49,4,0x393f42,.6);
        for(const j of s)R([-10,j*23,3],[-10,j*23,50],1.15,steel);
        for(let row=0;row<3;row++){
          const x=8-row*5,z=5+14*row;
          B(x-7,0,z,15,48,1,steel,.28,m);
          R([x,-24,z+3],[x,24,z+3],.62,nickel);
          for(let i=0;i<4;i++){
            const y=i*11.5-22.5,c=[ink,rust,cream,teal][(i+row)%4];
            const pts=(j,h,t=0)=>[x-.67-h*.32+t,j+y,z+h];
            const H=13+2*this.r();
            this.face(pts(0,0),pts(10,0),pts(10,H),pts(0,H),c);
            this.face(pts(0,0,-1.6),pts(0,0),pts(0,H),pts(0,H,-1.6),cream);
            this.face(pts(0,H,-1.6),pts(0,H),pts(10,H),pts(10,H,-1.6),cream);
            this.face(pts(.8,H-3,.08),pts(7,H-3,.08),pts(7,H-1,.08),pts(.8,H-1,.08),i===row?ink:0xe5dbc1);
          }
          for(const j of s)R([-10,23*j,z],[x,23*j,z],.68,steel);
        }
      } else if(k==="commercialFridge"){
        for(const i of s)for(const j of s)B(i*18,j*28,3,5,6,6,steel,.86,m);
        B(-2,0,58,43,65,107,0x798382,1.5,m);
        B(20,0,99,3,63,21,steel,.6,m);
        for(let i=0;i<7;i++)B(22,0,92+i*2.45,1.5,59,1.13,black,.25);
        for(const j of s){
          B(20,j*16,47,4,31,81,0xa6adaa,.7,m);
          for(const z of [14,74]) B(22,j*31,z,2,2.5,7,steel,.3,m);
          for(const z of [39,63])R([22,j*4,z],[25,j*4,z],.9,nickel);
          R([25,j*4,39],[25,j*4,63],1.1,steel);
        }
        B(22.6,22,100,.7,12,6,0x384942,.17);
      } else if(k==="foodChiller"){
        B(-17,0,49,7,144,96,0x858e8a,.64,m);
        B(1,0,12,44,145,24,0xa1aba9,1.5,m);
        B(1,0,92,46,145,11,teal,1.22,m);
        B(3,0,85,38,138,3,0xbfc9bd,.5);
        for(let z=5;z<=16;z+=2.6)B(23.4,0,z,1,134,1.4,steel,.21,m);
        for(const j of s)B(0,71*j,55,42,3.2,64,0x8c9796,.8,m);
        for(let n=0;n<4;n++){
          const z=25+n*16,x=24-n*3.5;
          B((x-14)/2,0,z,x+14,140,2,nickel,.4,m);
          B(x,0,z,1.6,141,3,teal,.28,m);
          for(let j=0;j<8;j++){
            if((j*5+n*7)%5===j%4||this.r()<.34)continue;
            B(x-9,17.2*j-61,z+4.5,14,13,7,[cream,rust,ink][(j+n)%3],.8);
          }
        }
      } else if(k==="drinkRow"){
        for(let j=0;j<15;j++){
          const y=(j-7)*5.26,h=11+this.r()*2.8;
          const c=[0x506754,0x795734,0x4b686e][Math.floor(j/5)];
          this.ring([0,y,0],[0,y,h*.58],1.93,1.94,c,surface.glass,7,true);
          this.ring([0,y,h*.58],[0,y,h*.77],1.94,.79,c,surface.glass,7);
          this.ring([0,y,h*.77],[0,y,h],.79,.79,c,surface.glass,7,true);
          R([0,y,h-.79],[0,y,h],.99,j%2?cream:rust,7);
          this.face([1.9,y-1.2,2],[1.9,y+1.2,2],[1.9,y+1.2,6.3],[1.9,y-1.2,6.3],cream);
        }
      } else if(k==="milkCarton"){
        this.profile([[0,0,0,6.7,6.7,.23],[0,0,12,6.7,6.7,.2],
                      [0,0,15,6.7,.63,.12],[0,0,16,6.7,.63,.1]],0xd8d4ba);
        B(0,0,5,6.83,6.83,6,teal,.22);
        B(0,0,10.5,6.83,6.83,.84,ink,.22);
      } else if(k==="squashedCan"){
        this.profile([[0,0,0,4,4,1.2],[-.51,.63,.9,3.2,4.3,1],
                      [.34,.22,1.8,4,4.6,1.6],[-.13,0,2.8,3.6,3.7,1.6]],rust,m);
        R([-.13,0,2.7],[-.13,0,3],1.8,nickel,9);
        B(-.1,-.6,3.07,.7,1,.15,black,.2);
      } else if(k==="cageCart"){
        B(0,0,9,30,114,4,0x525951,1,m);
        for(const i of s)for(const j of s){
          R([i*13,j*47,3.7],[i*10,j*47,3.7],3.7,black,9);
          R([13*i,53*j,10],[13*i,53*j,75],1.25,steel);
        }
        for(const j of s) {
          for(const z of [27,50,74])R([-13,j*53,z],[13,j*53,z],1,steel);
          for(const x of [-7,0,7])R([x,j*53,12],[x,j*53,74],.5,nickel,4);
        }
        for(const z of [27,50,74])R([-13,-53,z],[-13,53,z],1,steel);
        for(let i=-4;i<=4;i++)R([-13,11*i,11],[-13,11*i,74],.53,nickel,4);
      }
    }
    furnish() {
      const kind=this.kind,metal=surface.metal;
      const slab=(...args)=>this.slab(...args),rod=(...args)=>this.rod(...args);
      const post=(x,y,z,h,r,c=steel)=>this.ring([x,y,z],[x,y,z+h],r,r,c,metal,10,true);
      const sides=[-1,1];
      switch(kind) {
        case "serviceFrame": case "hoseReel": case "fuseCabinet": case "compressor":
        case "fallenTree": case "flowerTub":
          this.serviceFitout();break;
        case "singlePallet": case "trafficDrum": case "waterDrum": case "waterJug":
        case "produceBin": case "woodChest": case "roadCase": case "splitCase":
          this.loadout();break;
        case "trussLamp": case "batteryLamp": case "siteLamp": case "wallLamp":
        case "towGenerator": case "micStand": case "wedge": case "foldedTable":
          this.stageKit();break;
        case "coffeeTable": case "counterStool": case "merchShelf": case "newsRack":
        case "utilityCart": case "trestle":
        case "commercialFridge": case "foodChiller": case "drinkRow": case "milkCarton":
        case "squashedCan": case "cageCart":
          this.storeKit();break;
        case "trauma": this.aidTent();break;
        case "cloth256": this.canvasFence();break;
        case "woodstack": case "waterrack": this.supplies();break;
        case "fieldRelay": {
          // Preview-only field intercom. The handset and curved cord make
          // the call point recognisable from both southern approaches.
          slab(0,5,-1,31,14,39,0x575b53,1.2,metal);
          slab(0,-2,-1,26,1.6,35,0x262924,.4,metal);
          slab(4,-3,8,13,1.2,7,0x879c85,.5);
          for(let i=0;i<3;i++)for(let j=0;j<4;j++)
            slab(i*4,-4,-j*4,3.2,2,2.8,j===3&&i===2?0x955544:0x6f7065,.28,metal);
          for(const k of sides){
            slab(-8,-6,k*10,6.4,6.1,7.2,0x302f2b,1.1);
            rod([-8,-8,k*10],[-8,-11,k*6],2.1,black);
            rod([-13,-3,k*11],[-23,-12,k*11],.75,nickel);
          }
          rod([-8,-11,-6],[-8,-11,6],2.1,black);
          for(let i=0;i<11;i++){
            const p=t=>[-9-4*Math.sin(t*.32),-7-2*Math.sin(t*.31),-13-7*Math.sin(t*.34)];
            rod(p(i),p(i+1),.63,black);
          }
          rod([-23,-12,-12],[-23,-12,12],1.15,nickel);
          break;
        }
        case "generator": this.radioTrailer();break;
        case "supplyhumvee": this.fieldTruck();break;
        case "hedge256": this.hedge();break;
        case "screen256": case "yardbox": case "skipbin": case "curb128":
          this.worksite();break;
        case "board": {
          // Plank the wall without hiding its existing window texture.
          for(const s of sides) slab(s*44,1,56,5,5,99,0x533827,.5);
          for(let i=0;i<5;i++) {
            const incline=[-.12,.14,-.55,-.07,.08][i]+(this.r()-.5)*.11;
            const y=i===2?8:4.5,z=[12,29,56,81,98][i];
            const color=tint(0xac7e54,.63+this.r()*.55);
            const a=-48-6*this.r(),b=49+this.r()*6;
            const half=5.6+this.r()*2.5;
            const P=(x,d,r)=>[x,y+d,z+incline*x+r];
            this.face(P(a,2,-half),P(a,2,half),P(b,2,half),P(b,2,-half),color);
            for(const sign of sides) {
              const h=half*sign,x=sign*44;
              this.face(P(a,2,h),P(b,2,h),P(b,-1,h),P(a,-1,h),tint(color,.61));
              rod(P(x,2,0),P(x,2.55,0),.87,black);
            }
            for(let j=0;j<6;j++) {
              const h=half*(this.r()-.5)*1.9;
              const start=a+58*this.r(),end=start+(b-start)*this.r();
              this.face(P(start,2.04,h),P(end,2.04,h+.27),P(end,2.04,h-.32),null,tint(color,.5+this.r()));
            }
          }
          break;
        }
        case "bag": {
          // A zipped, sealed gray tarpaulin with reinforced seams and webbing.
          const rows=[[-42,6,2],[-40,10,8],[-36,11,10],[-31,10,9],[-27,12,8],
            [-23,16,14],[-17,16,15],[-9,15,13],[-4,14,12],[5,14,11],
            [10,13,12],[16,13,11],[22,11,9],[29,11,9],[35,10,8],[39,9,6],[42,6,2]];
          let prev;
          for(const [x,w,h] of rows) {
            const row=[];
            for(let i=0;i<14;i++) {
              const a=i*TAU/14,c=Math.cos(a),s=Math.sin(a);
              row.push([x+this.r()*.7,w*c*(.9+.15*this.r()),.9+(s>0?h*s*(.95+.11*this.r()):.9*s)]);
            }
            if(prev) {
              for(let j=0;j<14;j++) {
                const k=(j+1)%14;
                this.face(prev[j],prev[k],row[k],row[j],tint(0x929895,.88+.19*this.r()),metal);
              }
              for(const j of [0,7]) rod(prev[j],row[j],.5,0x61645f);
              rod(add(prev[4],[0,0,.3]),add(row[4],[0,0,.3]),.46,black);
            } else this.face(row[0],row[3],row[7],row[10],steel);
            prev=row;
          }
          for(const s of sides) for(const x of [-21,17]) {
            const y=s*(x<0?15:12);
            rod([x-4,y,2],[x-3,y+s*3,2],.84,black);
            rod([x-3,y+s*3,2],[x+3,y+s*3,2],.84,black);
            rod([x+3,y+s*3,2],[x+4,y,2],.84,black);
          }
          slab(-29,3,9.6,5.8,3.4,.42,0xd7ceb5,.2);
          break;
        }
        case "warning":
          post(0,0,0,3,9,steel);
          this.ring([0,0,3],[0,0,14],7,6,0xff4514,surface.light,16,true);
          this.ring([0,0,8],[0,0,11],7.2,7,0xffaa40,surface.light,16,true);
          this.ellipsoid([0,0,14],[6,6,2.8],0xff5d21,0,surface.light);
          break;
        case "medicalCases": case "toolCases": {
          // Generic miniature cases stand in for the game's equipment entities.
          const medical=kind==="medicalCases";
          for(let i=0;i<4;i++) {
            const x=i*46-69;
            const col=medical?0xe4dfd0:[0x414f49,0x74806a,0x3c4b51,0x856d47][i];
            const h=medical?19:17+i*2;
            slab(x,0,h*.5,35,24,h,col,4);
            slab(x,0,h-.5,36,25,4,col,4);
            for(const s of sides) {
              slab(x+s*11,0,h*.5+1,2.6,25.6,h+2.8,medical?0xd65341:steel);
              rod([x+s*6,0,h+2],[x+s*6,0,h+6],1.6);
              for(const t of sides) slab(x+s*11,t*13,h-4,4,1.5,6,nickel,.45);
            }
            rod([x-6,0,h+6],[x+6,0,h+6],1.6);
            if(medical) {
              slab(x+17.7,0,10,1,14,4,0x298a83,.4);
              slab(x+17.7,0,10,1,4,14,0x298a83,.4);
            } else {
              slab(x+17.7,0,10,1,13,6,0xe1b961,.3);
              for(let t=-1;t<=1;t++) slab(x+18.4,t*3.6,10,.5,1.8,4,black,.14);
            }
          }
          break;
        }
        case "arena": this.arena(); break;
        case "trackwire512": case "trackwire64": case "wire256": {
          // Unbarbed field mesh. The shorter bays also close the returns at gates.
          const half=kind==="trackwire512"?256:kind==="wire256"?128:32;
          const green=kind==="wire256"?0x575f60:0x345647;
          // Never put the opaque wire plane in the distant or shadow pass.
          if(!this.far)for(const [y,h] of [[-half,4],[half,4],[half,126],[-half,4],[half,126],[-half,126]])
            this.vert([0,y,h],[1,0,0],0x718574,surface.chain,y,h);
          const posts=half===32?[-30,30]:half===128?[-126,0,126]:[-254,-128,0,128,254];
          for(const y of posts){
            this.ring([0,y,0],[0,y,128],2.15,2.05,green,metal,this.far?4:8);
            if(!this.far){
              post(0,y,0,6,3.3,0x645440);
              post(0,y,125,3,2.8,0x484e48);
              for(const h of [9,62,122])rod([-2.4,y,h],[2.4,y,h],1.14,0x826046);
            }
          }
          for(const z of [5,126]) rod([0,-half,z],[0,half,z],1.65,green);
          if(!this.far)for(const z of [36,92]) rod([0,-half,z],[0,half,z],.72,green);
          break;
        }
        case "rail":
          for(const z of [19,42]) rod([-63,0,z],[63,0,z],1.42,nickel);
          for(const x of [-62,0,62]){
            post(x,0,0,42,1.4,steel);
            slab(x,0,1,6,3,2,0x746656,metal);
          }
          break;
        case "flood":
          slab(-5,0,0,9,19,9,0x3a4044,metal);
          slab(-9.6,0,0,1,16,7,0xaaa899,2);
          for(const y of [-6,-3,0,3,6]) slab(-10.2,y,0,.55,.6,7,steel,metal);
          for(const y of sides) rod([-4,y*8,2],[-4,y*8,6],.7,nickel);
          break;
        case "drinking":
          slab(4,0,18,8,15,28,0x949b97,metal);
          slab(13,0,27,10,15,9,0xb3b5ac,metal);
          slab(11,0,31.8,12,13,.7,0x535852,metal);
          for(const y of [-7,7]) slab(11,y,32,15,1.2,2,nickel,metal);
          post(6,-4,32,3.5,1.1,nickel);
          rod([6,-4,35.5],[9,-4,35.5],.95,nickel);
          post(12,0,32.1,.2,1.6,black);
          for(let z=10;z<18;z+=2)slab(8.2,0,z,.4,10,.7,steel,metal);
          break;
        case "stands":
          for(let i=0;i<6;i++) {
            // The six risers are in field.py, with the high tread at y=0.
            // Endcaps and bolts stay inside the 128 HU slot between aisles.
            const y=-160+32*i,z=-80+16*i;
            if(this.far){
              slab(0,y,z+17,128,12,2,0x82999b);
              for(const s of sides)slab(51*s,y,z+8,3,8,16,steel);
              continue;
            }
            for(const s of sides) {
              slab(0,y+s*3.2,z+17,128,5.6,2,0x82989b,.5,metal);
              slab(s*51,y,z+1,7,12,2,0x464644,.25,metal);
              rod([s*51,y,z+1],[s*51,y,z+16],1.8,0x687474);
              slab(s*51,y,z+15,5,12,2,0x535c61,.2,metal);
              for(const t of sides)post(s*51,y+t*3,z+17.96,.04,.7,0x3d3933);
            }
            rod([-50,y,z+10],[50,y,z+10],1.35,0x424d53);
            for(let j=0;j<6;j++){
              const x=this.r()*109-55;
              this.face([x,y-6.01,z+16.5],[x+6,y-6.01,z+17.3],[x+3,y-6.01,z+17.5],null,0x6b5848);
            }
          }
          break;
        case "truss128": case "truss256": case "truss320": {
          const l=kind==="truss320"?160:kind==="truss128"?64:128;
          for(const s of sides) {
            for(const k of sides) rod([14*s,-l,14*k],[14*s,l,14*k],2.2,nickel);
            const step=this.far?64:32;
            for(let i=-l;i<l;i+=step){
              const h=14*(((i+l)/step)%2?-1:1);
              this.ring([14*s,i,h],[14*s,i+step,-h],1.3,1.3,nickel,metal,4);
              if(!this.far)this.ring([h,i,14*s],[-h,i+step,14*s],1.3,1.3,nickel,metal,4);
            }
          }
          break;
        }
        case "cable": {
          const point=i=>[7*Math.sin(i*.42)+6*Math.sin(i*.26),i*5,1.5];
          for(let i=0;i<40;i++)rod(point(i),point(i+1),.96,black,4);
          for(const y of [0,198])slab(0,y,1.5,5,5,3,steel,.4);
          break;
        }
        case "turnstile":
          slab(-2,0,22,11,54,44,0x728078,2,metal);
          slab(-2,0,45,13,54,4,steel,2,metal);
          slab(-2,-15,47,7,10,.6,0x435652);
          rod([-7,0,25],[-12,0,25],5,steel);
          for(let i=0;i<3;i++)rod([-12,0,25],[-34,17*Math.cos(TAU*i/3),25+17*Math.sin(TAU*i/3)],1.33,nickel);
          break;
        case "concrete":
          this.profile([[0,0,0,20,112,2],[0,0,9,20,112,2],[0,0,23,10,109,1],[0,0,48,7,109,1]],0x827d73,surface.rock);
          for(const s of sides)for(const q of sides)slab(s*4.3,q*44,38,1,9,6,0xab793c,.3);
          break;
        case "sandbag": this.bagsOfSand();break;
        case "buoy":
          this.ring([-13,0,0],[13,0,0],2,2,0xc5c5b8,0,10,true);
          for(const s of sides)this.ring([0,0,0],[s*9,0,0],6,5,s<0?0xa0462c:0xe0d7b6,0,12,true);
          break;
        case "poolladder":
          for(const t of sides){
            const pt=n=>[12*Math.cos(n*.314),t*10,65+12*Math.sin(n*.314)];
            for(let n=0;n<10;n++)rod(pt(n),pt(n+1),1.29,nickel);
            rod(pt(0),[12,t*10,0],1.29,nickel);
            rod(pt(10),[-12,t*10,45],1.29,nickel);
            post(-12,t*10,44,2,3,steel);
          }
          for(let i=0;i<4;i++)slab(12,0,i*12+3,6,19,1.6,0x818787,.5,metal);
          break;
        case "sidetable":
          slab(0,0,28,36,86,4,0xb1a78e,3);
          for(const s of sides)for(const k of sides)rod([14*s,36*k,1],[14*s,29*k,27],1.6);
          break;
        case "clipboard":
          slab(0,0,.4,14,10,.8,0xe1dfd3);slab(5.5,0,1,2,5,.4,steel);break;
        case "speaker":
          slab(0,0,51,38,34,102,black);
          for(const z of [20,49,80])this.ring([18,0,z],[20,0,z],13,13,0x383d42,5,12,true);
          break;
        case "water":
          slab(0,0,23,18,15,46,0xcecdce);
          this.ring([0,0,46],[0,0,65],7,8,0x5596b3,2,14,true);
          break;
        case "closetDoor":
          slab(0,0,55,5,55,110,0x586060);
          for(const s of [-1,1]){
            slab(0,29*s,56,6,4,112,0x424548);
            for(const z of [10,89])slab(2*s,0,z,1,46,1.5,0x43494a);
            slab(4*s,19,43,4,3,11,0x30332f);
            slab(7*s,16,45,3,10,3,0xaaa994);
          }
          break;
        case "rescueGate":
          slab(0,0,51,9,58,104,0x782d24);
          for(const s of [-1,1]){
            slab(5*s,0,61,2.5,42,50,0x21292c);
            for(let y=-20;y<=20;y+=10)slab(8*s,y,61,4,3,54,0x4a4641);
            for(const z of [11,21,40,88,96])slab(7*s,0,z,3,58,5,0x63544b);
            slab(9*s,20,42,3,14,4,0xaaa583);
          }
          break;
        case "fuelCan":
          this.slab(0,0,7.5,12,7.5,15,0xa94126,1.5,surface.fuel);
          this.slab(0,0,17,7,5,2,0xa83a25,.6,surface.fuel);
          this.slab(4.5,0,16,2,4,2,0x171815,.3);
          this.ring([3,0,15],[8,0,20],.93,1.2,0xca9551,5,7,true);
          for(let q of [-1,1]) {
            for(let i=0;i<11;i++)slab(-4+i*.8,3.72*q,2+i*.97,.97,.73,.93,0xc34a2f);
          }
          break;
        case "checkpoint":
          for(const s of [-1,1]) slab(0,26+s*31,2,13,6,113,0x712e25);
          slab(0,26,57,12,68,7,0x773528);
          break;
        case "grass": {
          for(let i=0;i<54;i++) {
            const a=i*2.4014,p=pol(a,Math.sqrt(this.r())*27,0);
            const tip=add(p,pol(a,6+this.r()*11,7+this.r()*19));
            this.face(p,add(p,pol(a+1.57,2.8,0)),tip,null,tint(0x71904b,.67+this.r()*.54));
          }
          break;
        }
        case "litter":
          for(let i=0;i<8;i++) {
            const a=i*2.4,p=pol(a,10+this.r()*38,1.1+this.r());
            const u=pol(a,5+this.r()*9,0),v=pol(a+1.57,8+this.r()*7,this.r());
            this.face(p,add(p,u),add(add(p,u),v),add(p,v),[0xe2dcc7,0xbcafa1,0x918170][i%3]);
          }
          break;
        case "cone":
          slab(0,0,1.6,22,22,3.2,black,3);
          for(const [a,b,col] of [[3,11,0xe36229],[11,16,0xf6efe3],[16,22,0xe36229],[22,25,0xf6efe3],[25,33,0xe36229]]) {
            this.ring([0,0,a],[0,0,b],9-a*.23,9-b*.23,col,0,14);
          }
          break;
        case "opencase":
          for(const s of sides){
            slab(8.6*s,0,2,17,47,4,0x4b4137,2);
            slab(8.6*s,0,4.1,15,45,.3,0x766251,1.5);
            for(let i=-1;i<=1;i++)slab(8.6*s,i*13,4.4,13,11,1,[0x5c7476,0xb7ac97,0x41413a][i+1],1.1);
          }
          break;
        case "holdall":
          this.profile([[0,0,0,13,33,4],[0,0,9,14,35,5],[0,0,16,9,31,4]],0x5b5546);
          for(const s of sides){
            for(const t of sides)rod([s*6,t*8,5],[s*2,t*5,21],.87,black);
            rod([s*2,-5,21],[s*2,5,21],.87,black);
          }
          break;
        case "parcel": case "filebox": {
          const file=kind==="filebox";
          slab(0,0,7,22,17,14,file?0x989988:0x9c7b52,.46);
          if(file){
            slab(0,0,14,23,18,2,0xbfb99c,.35);
            slab(11.1,0,11,.24,9,2.5,0x3d3932,.2);
          }else{
            slab(0,0,14,22,2.3,.2,0xc2a774,.28);
            for(const t of sides)slab(11*t,0,7,.35,2.3,14,0xbba272,.1);
            slab(2,4,14,7,4,.17,0xd1c6ae,.15);
          }
          break;
        }
        case "shroud": this.sealedBag();break;
        case "shoe":
          this.profile([[0,0,0,11,20,4],[0,0,3,11,21,4],[0,-3,7,10,14,4]],0x473c34);
          slab(0,-6,8,9,8,3,0x2a2523,3);
          for(let j=0;j<3;j++)rod([-4,1+2*j,7-j],[4,2+2*j,7-j],.42,0xaea795);
          break;
        case "can":
          this.ring([0,0,0],[0,0,1],2.4,3,nickel,metal,10,true);
          post(0,0,1,6,3,0x89372d);
          this.ring([0,0,7],[0,0,8],3,2.4,nickel,metal,10,true);
          post(0,0,4,1.1,3.04,0xd2b790);
          post(0,1,8,.1,.7,black);
          break;
        case "plastic": case "bottle": {
          const pet=kind==="plastic",body=pet?0x769390:0x394c35;
          post(0,0,0,10,3,body);
          this.ring([0,0,10],[0,0,12],3,1.13,body,surface.glass,10);
          post(0,0,12,3,1.13,body);
          post(0,0,15,1,1.3,pet?0x3b6373:0x927a45);
          post(0,0,3.7,4.7,3.03,pet?0x597785:0xb1a27e);
          post(0,0,4,1.1,3.05,pet?0xb1b8af:0x792f24);
          if(pet)for(const z of [1,2,9])post(0,0,z,.38,3.07,0x7e908b);
          break;
        }
        case "saucepan": case "stewPot": case "coffeePot": {
          const pan=kind==="saucepan",coffee=kind==="coffeePot";
          const h=pan?5:11;
          this.ring([0,0,0],[0,0,h],5,6,coffee?0x4b4b3c:0x737973,metal,14,true);
          post(0,0,h-.6,.65,6.4,nickel);
          if(pan){
            rod([0,5,4],[0,15,7],1.13,black);
            post(0,0,h,.1,5.6,0x503c2e);
          }else{
            this.ring([0,0,h],[0,0,h+1],6,3.7,coffee?black:0x918f85,metal,14,true);
            post(0,0,h+1,1.4,1.25,black);
            if(coffee){
              for(const z of [2,10])rod([-5,0,z],[-9,0,z],.9,black);
              rod([-9,0,2],[-9,0,10],.92,black);
              this.ring([5,0,7],[9,0,11],2,1,nickel,metal,9);
            }else for(const s of sides)rod([0,5*s,8],[0,8*s,9],1.25,black);
          }
          break;
        }
        case "toilet":
          slab(6,0,24,12,27,25,0xb9b9a9,3);
          slab(6,0,37,13,28,2,0xd1cfc0,2);
          this.profile([[20,0,0,22,17,5],[21,0,9,19,17,6],[24,0,18,34,27,8]],0xb9bcb1);
          slab(24,0,19,35,28,3,0xe1dfd4,10);
          slab(24,0,20.6,26,21,.4,0x666966,8);
          break;
        case "towel":
          rod([3,-14,31],[3,14,31],.75,nickel);
          for(const s of sides)rod([0,s*14,31],[3,s*14,31],.82,nickel);
          for(let i=-5;i<=5;i++)slab(3+.44*Math.sin(i*2),i*1.85,16,1.1,2.15,32+this.r(),tint(0x9b9780,.94+.08*this.r()),.15);
          break;
        case "soap":
          slab(0,0,3.4,4,4,6.8,0x68928a,1.2);
          post(0,0,6,3,.7,steel);
          rod([0,0,9],[2,0,9],.36,nickel);
          break;
        case "roll":
          this.ring([0,-3,4],[0,3,4],3,3,0xbdb7a3,0,12,true);
          this.ring([0,-3.1,4],[0,3.1,4],1,1,0x615242,0,10,true);
          slab(3,0,2,.2,6,4,0xc6c3b0,.15);
          break;
        case "mop":
          this.profile([[0,0,3,25,22,4],[0,0,21,31,24,4]],0x9a7534);
          slab(0,0,21,29,22,1,0x473f31,4);
          slab(-9,0,24,11,21,7,0x8d793f,1);
          for(let i=-3;i<=3;i++)slab(-9,2.5*i,27.6,8,1,.3,0x5b4525,.3);
          rod([1,2,20],[18,8,56],.94,0x88765b);
          for(const s of sides)for(const t of sides)rod([s*10,t*9,3],[s*10,t*12,3],3,black);
          break;
        case "luggage":
          slab(0,0,16,14,24,29,0x715344,4);
          for(const s of sides) {
            slab(0,s*8,16,14.5,2,30,0x3c3838);
            post(0,s*5,30,13,.8,nickel);
            rod([-5,s*10,2],[5,s*10,2],2.2,black);
          }
          rod([0,-6,43],[0,6,43],1.7,black);
          break;
        case "pillow": {
          this.profile([[0,0,-4,41,21,7],[0,0,-1.2,54,29,7],[0,0,0,56,30,6],[0,0,2.2,50,28,7],[0,0,4,34,17,6]],0xe0dfd4);
          for(const s of sides)rod([-21,15*s,0],[21,s*15,0],.3,0x959b96);
          break;
        }
        case "plate":
          this.ring([0,0,0],[0,0,.92],3.1,4,0xf2e8d5,0,14,true);
          this.ring([0,0,.92],[0,0,1.1],3.8,3.94,0xd6ccbc,0,14);
          break;
        case "mealbox":
          this.profile([[0,0,-3,8,10,1.8],[0,0,1,11,13,1.3],[0,0,1.5,11.3,13.2,1.4],[0,0,3,9,11,1.3]],0xf5eadb);
          slab(0,0,.95,11.2,13.1,.23,0xa7a18e,1.3);
          break;
        case "medcart":
        case "iv":
          for(const s of sides) {
            rod([0,0,4],[s*12,s*11,2],1.6,steel);
            rod([0,0,4],[s*12,-s*11,2],1.6,steel);
          }
          if(kind==="iv"){
            post(0,0,3,67,1.2);rod([0,-9,69],[0,9,69],1.1);
            slab(0,6,60,4,7,13,0xc5d7ce,.7);
            rod([0,6,53],[6,8,30],.4,0xbcd4cd);
          }else{
            slab(0,0,21,25,29,33,0x78958e,1.5);
            for(let i=0;i<3;i++)slab(13,0,11+10*i,1,25,8,0xbbd0cc);
            slab(0,0,38,27,32,2,0xd6dcd4,.5);
          }break;
        case "register":
          slab(0,0,3,16,20,6,0x394349,1);
          slab(-4,0,8,8,18,6,0x8d9a99,.75);
          slab(1,0,9,1,14,4,0x71957f);
          for(let j=-4;j<=4;j++)slab(5,j*1.9,6.5,4,1.4,1,0x999e94);
          break;
        case "basin":
          slab(0,0,16,10,12,32,0xc0c6c0,2);
          slab(0,0,32,22,24,7,0xdadfd8,2);
          slab(1,0,35.8,16,17,.4,0x959c99,1);
          post(-8,0,35,7,1);
          rod([-8,0,42],[-2,0,42],1);
          break;
        case "cooler":
          slab(0,0,20,17,18,40,0xd1d5d3,2);
          slab(8,0,29,1,13,11,0x283336);
          post(0,0,40,15,7,0x6a8391);
          break;
        case "vent":
          this.profile([[0,0,-20,32,72,2],[0,0,-15,34,74,2],[0,0,-1,20,58,1]],0x6e7373);
          for(let i=-4;i<=4;i++)slab(0,i*7,-20,29,3,1,0x172026);
          break;
        case "kitchen":
          slab(11,0,20,25,64,40,0x777c7a,1);
          slab(11,0,42,26,65,4,0xb0b5b1,.6);
          for(const j of sides)slab(24,j*15,21,1,28,34,0x545c58);
          break;
        case "teapot":
          this.ring([-1,0,0],[-1,0,5.5],2.7,2.4,0xb7b6a9,5,11,true);
          this.ring([-1,0,5.6],[-1,0,6.4],2.6,1.8,0xc8c6b0,5,11,true);
          this.ring([1,0,1.8],[4,0,4.9],1.1,.56,0xdad7c8,5,7,true);
          for(const s of sides) rod([-1,s*2.25,4],[-1,s*1.95,8],.26,steel);
          rod([-1,-2,8],[-1,2,8],.44,black);
          break;
        case "rescueRadio":
          // Mounted just north of the landing marker so the player faces the
          // set after a half turn. Leave the marked viewpoint itself walkable.
          slab(0,29,9,66,28,15,0x313733,2,metal);
          for(const x of [-25,25]) post(x,29,16,54,2,steel);
          slab(0,28,52,62,21,34,0x45534a,2,metal);
          slab(0,17,53,57,2,28,black);
          slab(-10,15.5,60,29,1,6,0xf8b156,.25,surface.light);
          for(let j=0;j<10;j++)slab(-23+j*3,14.6,60,1,.6,j%3?2:4,0x5a4922,.1);
          for(let i=0;i<5;i++)slab(-11,15,43+i*2,25,1,.85,steel,.1);
          for(const x of [12,22])this.ring([x,14,47],[x,11,47],3,3,nickel,metal,10,true);
          post(19,27,69,34,.7,nickel);
          post(19,27,103,6,1.2,0xe85731);
          break;
        case "fuelCan":
          this.profile([[0,0,0,17,9,1],[0,0,2,19,10,2],[0,0,18,19,10,2],
                        [-2,0,21,15,10,2]],0xce3422,surface.fuel);
          for(const side of sides){
            const face=side*5.15;
            for(const j of sides)rod([-7,face,10-j*6],[7,face,10+j*6],.72,0x97251c);
            slab(0,side*5.7,10,5,.72,5,0xe0c084,.2);
            rod([-7,side*2.4,20],[-6,side*2.4,25],1.05,0xbc2b23);
            rod([-6,side*2.4,25],[1,side*2.4,25],1.05,0xbf3225);
            rod([1,side*2.4,25],[2,side*2.4,20],1.05,0xbf3225);
          }
          this.ring([6,0,19],[8,0,23],2.6,2.7,black,metal,10,true);
          this.ring([8,0,23],[8.8,0,24.6],3.2,3.2,0xffb239,metal,10,true);
          break;
        case "fuelGenerator":
          slab(0,0,8,143,94,15,0x272e32,3,metal);
          for(const s of sides) {
            this.ring([-34,s*42,15],[-34,s*51,15],18,18,black,metal,18,true);
            this.ring([-34,s*51,15],[-34,s*52,15],10,9,steel,metal,14,true);
            slab(0,s*45,14,141,3,5,0xd59326,1);
            for(const u of sides)post(66*u,41*s,12,79,2.8,steel);
            rod([-66,s*41,91],[66,s*41,91],2.9);
          }
          slab(0,0,53,125,82,68,0xb78036,4,metal);
          slab(0,0,87,119,78,5,0x534b3e,4,metal);
          slab(35,-42,55,42,4,44,0x323634,2);
          for(let i=0;i<8;i++)slab(36,-45,38+i*3,33,2,1,steel,.2,metal);
          for(let i=0;i<9;i++)slab(-36,-43,39+i*4,34,4,2,black);
          for(const x of [23,36,49])this.ring([x,-44,69],[x,-46,69],3,3,nickel,metal,10,true);
          this.ring([4,-41,55],[4,-60,55],10.5,9,0xf8a832,surface.light,18,true);
          this.ring([4,-60,55],[4,-61,55],7,7,black,metal,18,true);
          this.ring([4,-60,55],[4,-60.6,55],9.6,9.6,0xffac26,surface.light,16);
          slab(0,-45,78,41,2,5,0x292b2c);
          slab(0,-46,78,39,1,2.6,0xe5ba71,.2,surface.light);
          for(let i=0;i<10;i++)slab(-53+i*5,-41.6,27,3,1,5,i%2?black:0xeeb42b,.2,metal);
          post(-43,21,90,20,4,black);
          this.ring([-43,21,110],[-55,21,113],4,4,0x383838,metal,9,true);
          break;
        case "fuelTick":
          slab(0,0,0,5,2,3,0x7cf3a9,.3,surface.light);
          break;
        case "ladder":
          for(const s of sides) {
            slab(3,s*13,0,5,3.4,116,0x40494b,.35,metal);
            for(const h of [-45,45])slab(1,s*13,h,5,4,4,0x7b6553,.4,metal);
          }
          for(let i=-3;i<=3;i++)this.ring([3,-13,i*16],[3,13,i*16],1.2,1.2,i%3?steel:0x847262,metal,8);
          break;
        case "wire512": this.barrierWire();break;
        case "bike": this.bicycle();break;
        case "hatchback": case "alarmcar": case "car": this.saloon();break;
        case "van": case "train": case "bus": case "truck": case "ambulance": this.vehicle(); break;
        case "plazaBench":
          // Broad double-sided outdoor bench. Keep the boards at seat height
          // rather than stretching the depth of an ordinary single bench.
          for(const s of sides){
            for(let j=0;j<5;j++)slab(0,s*(6+j*6),18,128,5.4,2.6,0x926b48,.5);
            for(let j=0;j<2;j++)slab(0,s*(7-2*j),26+j*6,128,2.7,5.1,0x78573c,.5);
            for(let x of [-52,0,52]){
              rod([x,s*30,1],[x,s*26,17],2.1,steel);
              rod([x,s*31,16],[x,0,16],1.7,steel);
              rod([x,s*11,16],[x,s*3,34],1.3,steel);
              slab(x,s*30,1,7,9,2,0x535051);
            }
          }
          break;
        case "lockerBench":
          for(let j=-2;j<=2;j++)slab(0,4*j,18,94,3.6,2,0x937657,.36);
          for(const x of [-33,33]){
            for(const s of sides)rod([x,9*s,1],[x,7*s,17],1.4,steel);
            rod([x,-8,16],[x,8,16],1.5,steel);
          }
          rod([-33,0,9],[33,0,9],1.45,steel);
          break;
        case "bench":
          for(let j=-2;j<=2;j++) slab(0,j*4.9,19,89,4.4,2.6,wood,1);
          for(let j=0;j<3;j++) slab(0,12+j*1.2,26+6*j,89,2.5,5.4,wood,1);
          for(const x of [-33,33]) {
            rod([x,-13,1],[x,-7,18],2.1);
            rod([x,10,1],[x,7,18],2.1);
            rod([x,-11,16],[x,10,16],2.4);
            rod([x,10,15],[x,17,41],1.85);
            rod([x,-11,17],[x,-11,28],1.32);
            rod([x,-11,28],[x,11,28],1.45);
          }
          break;
        case "shuttle":
          // Back panes and collision are handled separately by micro.verge.
          for(const s of sides){
            for(const v of [-23,30])post(s*102,v,0,108,2.5,steel);
            rod([s*102,-28,99],[s*102,31,99],2.2,0x67726f);
            for(const j of [-1,1])rod([s*102,j*29,103],[s*102,0,114],1.66,steel);
            this.face([-108,0,116],[108,0,116],[108,s*36,104],[-108,s*36,104],0x50605d,metal);
            slab(0,s*35,103,216,2,5,0x627677,.4,metal);
            post(-29+s*56,5,0,21,2.6,steel);
          }
          for(const x of [-34,34])post(x,30,3,107,1.2,steel);
          for(const y of [-4,2,8,14])slab(-29,y,22,134,5.2,2.75,0x625347,.7);
          slab(0,30,93,202,2,11,0x435855,.6);
          slab(0,29,91,202,1,2,0xa49371,.16);
          break;
        case "hydrant":
          for(const [z,h,r] of [[0,6,9],[6,24,7],[29,4,9],[33,4,7],[37,4,3]])post(0,0,z,h,r,0x90382a);
          for(const s of sides)rod([0,6*s,23],[0,12*s,23],4.5,0x622f25);
          rod([5,0,23],[10,0,23],6,0x6d5a47);
          for(let j=0;j<5;j++)rod([10,j*1.6,23-j],[10,1.6+j*1.6,22-j],.37,steel,4);
          break;
        case "shortlamp":
          post(0,0,0,6,7,steel);
          this.ring([0,0,6],[0,0,130],3.1,1.89,steel,metal,9,true);
          post(0,0,130,5,6.4,black);
          this.ring([0,0,135],[0,0,154],4,7,0xb49d70,surface.light,8,true);
          this.ring([0,0,154],[0,0,164],8,1,0x33413d,metal,8,true);
          for(let n=0;n<4;n++)rod(pol(n*TAU/4,4,135),pol(n*TAU/4,7,154),.58,steel);
          break;
        case "lamp": case "pole": {
          const lamp=kind==="lamp";
          const h=lamp?238:287;
          const unlit=this.name==="unlitLamp";
          if(this.far){
            this.ring([0,0,0],[0,0,h],6,2,steel,metal,5);
            this.ring([0,0,h],[62,0,h+14],2,2,steel,metal,4);
            this.ellipsoid([61,0,h+13],[19,8,5],unlit?steel:0xb6a47f,0,unlit?metal:surface.light,6,3);
            break;
          }
          post(0,0,0,7,9);post(0,0,7,36,5.9);
          this.ring([0,0,43],[0,0,h],4,2.1,steel,metal,10);
          if(lamp) {
            const pts=[[0,0,h-15],[5,0,h],[18,0,h+10],[36,0,h+14],[54,0,h+14]];
            for(let j=1;j<pts.length;j++) rod(pts[j-1],pts[j],2.15);
            this.ellipsoid([61,0,h+14],[19,8,5.4],steel,0,metal);
            this.ellipsoid([61,0,h+11],[15,6,3.4],unlit?0x666d62:0xffe0a8,0,unlit?metal:surface.light);
          } else {
            for(const z of [h-9,h-33]) {
              rod([-43,0,z],[43,0,z],2.45);
              for(const x of [-36,-19,19,36]) post(x,0,z,7,2.7,nickel);
            }
          }
          break;
        }
        case "rubble":
          this.ellipsoid([0,0,0],[13,10,7],0x777067,.67,surface.rock,6,4);
          break;
        case "news":
          for(let i=0;i<3;i++){
            const x=-14+9*i,z=i===2?2:0;
            this.face([x,-14,z],[x+9,-14,-1],[x+9,13,1],[x,14,z],0xa19f8d);
            for(let j=-9;j<=8;j+=4)
              this.face([x+1,j,z+.3],[x+7,j,.42],[x+7,j+1,.54],[x+1,j+1,z+.4],0x6c6a60);
          }
          break;
        case "refuse":
          for(let j=0;j<7;j++){
            const x=this.r()*24,y=(j-3)*14,h=10+this.r()*13;
            this.ellipsoid([x,y,h*.66],[14,16,h],j%3?0x313734:0x60594c,.3,0,8,5);
            post(x,y,h*1.46,4,2.8,0x44463e);
          }
          break;
        case "dumpster":
          for(const s of sides)for(const t of sides)rod([s*19,t*30,4],[s*19,t*34,4],4,black);
          this.profile([[0,0,7,43,71,2],[0,0,46,52,79,2]],this.name==="dumpster2"?0x485c5a:0x54634f,metal);
          slab(0,0,47,53,80,3,0x36463d,.6,metal);
          for(const s of sides){
            slab(0,19.6*s,50,53,38,4,0x373d3c,1.3);
            for(let j=0;j<5;j++)slab(0,(5+7*j)*s,53,48,1.4,2,0x4b5351,.4);
            slab(s*24,0,39,3,74,2,0x6a513c,1,metal);
          }
          break;
        case "rock":
          this.ellipsoid([0,0,9],[43,28,22],0x898980,.43,surface.rock,8,4);
          this.ellipsoid([34,14,5],[18,19,11],0x767872,.54,surface.rock,7,4);
          break;
        case "officeChair":
          for(let i=0;i<5;i++){
            const leg=pol(i*TAU/5,13,3.5);
            rod([0,0,6],leg,1.31,0x343e43);
            this.ellipsoid([leg[0],leg[1],1.7],[2,1.7,1.7],black,0,0,6,4);
          }
          post(0,0,3,14,2.1,steel);
          slab(0,0,19,22,22,5,0x303e45,4);
          rod([-7,0,17],[-11,0,33],2.3,black);
          slab(-10,0,34,4,22,17,0x36484e,1.8);
          for(const s of sides){
            rod([1,11*s,19],[1,12*s,26],1.35,black);
            slab(0,12*s,27,13,3,2,black,.7);
          }
          break;
        case "foldingChair":
          slab(0,0,18,21,20,2.2,0x625d51,2.1);
          slab(-10,0,32,2.7,19,9,0x747265,.8);
          for(const s of sides){
            rod([-11,9*s,36],[9,9*s,1],.94,steel);
            rod([-10,9*s,1],[7,9*s,17],.94,steel);
            rod([-10,8*s,32],[-10,10*s,32],.75,nickel);
            rod([9*s,-9,1],[9*s,9,1],.97,steel);
          }
          break;
        case "lobby":
          slab(-1,0,12,35,38,13,0x494f4a,4);
          slab(5,0,19,28,29,7,0x686956,4);
          slab(-13,0,30,11,37,34,0x525947,5);
          for(const s of sides){
            slab(1,s*16,21,35,7,18,0x5a614f,3);
            for(const q of sides)post(q*13,s*15,0,8,1.9,0x42382d);
          }
          break;
        case "pianoStool":
          slab(0,0,17,19,41,4,0x322b26,1.9);
          for(const s of sides)for(const q of sides)post(s*8,q*18,0,15,1.3,0x3b2f29);
          break;
        case "chair":
          slab(0,0,19,18,20,3,0x385768,3);
          slab(-8,0,32,3,19,15,0x385768,1.4);
          for(const s of sides) {
            rod([-8,8*s,2],[-7,8*s,38],1.15);
            rod([9,8*s,2],[7,8*s,19],1.15);
          }
          break;
        case "easy":{
          const hide=0x634239;
          for(const y of sides){
            for(const x of sides)post(x*15,y*16,0,7,1.75,0x3d322c);
            slab(.6,17.3*y,21,42,9,20,hide,4);
            this.ellipsoid([.7,17.4*y,29],[21,4.7,3],0x835948,.01);
          }
          slab(1,0,11,43,39,13,0x4d362e,4);
          slab(6,0,19,35,30,9,0x835948,3.5);
          slab(-15,0,25,13,43,29,hide,3.5);
          slab(-9,0,30,10,31,19,0x76544b,4);
          break;
        }
        case "ovalCoffee":{
          const hn=22;
          for(const [z,rx,ry,h,c] of [[6,10,22,1.3,0x654731],[18.9,15,30,2.4,0x956345]]){
            const e=(j,t)=>[Math.cos(2*Math.PI*j/hn)*rx,Math.sin(2*Math.PI*j/hn)*ry,z+t*h/2];
            for(let j=0;j<hn;j++){
              this.face(e(j,-1),e(j+1,-1),e(j+1,1),e(j,1),0x513829);
              this.face([0,0,z+h/2],e(j,1),e(j+1,1),null,c);
              this.face([0,0,z-h/2],e(j+1,-1),e(j,-1),null,c);
            }
          }
          for(const x of sides)for(const y of sides)post(x*6,y*16,0,18,1.4,0x503326);
          break;
        }
        case "miniFridge":
          slab(-1,0,17,18.8,24.5,34,0xc4c5bf,1.2);
          for(const [z,d] of [[12.5,24],[29.5,9]]){
            slab(9,0,z,2.8,24.1,d,0xd1cfc5,.63);
            slab(10.5,6,z,1.1,2.3,d*.58,0x78766f,.5);
          }
          break;
        case "oven":
          slab(0,0,8.3,31,23.4,16,0xbcbbaf,.8);
          slab(3,-11.7,8.1,22,.6,13.3,0x262526,.6);
          slab(4,-12,8.1,16,.4,9.1,0x433f38,.6);
          for(const z of [6,11])rod([-12,-11.7,z],[-12,-12.6,z],1.8,steel);
          slab(-6.7,-12.5,8,1.2,1,11,0xd1d0cd,.4);
          break;
        case "drip":
          slab(-1,0,1,16,11,2,0x242527,.9);
          slab(-6,0,10,6.4,11,16,0x352b26,1.2);
          slab(0,0,16,14,10,4.1,0x282320,2);
          this.ring([2,0,2],[2,0,10],4.7,3.9,0x51493a,surface.glass,12,true);
          post(2,0,10,1.3,4.3,0x272826);break;
        case "sofa":
          slab(0,0,10,41,102,14,0x44535f,5);
          slab(-15,0,27,13,102,31,0x495b62,4);
          for(const s of sides) {
            slab(0,s*47,21,42,10,20,0x506977,4);
            slab(4,s*21,18,35,41,10,0x6d868c,4);
            slab(-8,s*21,31,10,41,25,0x69818a,4);
          }
          break;
        case "bed":
          slab(0,0,12,47,97,5,steel,3);
          slab(0,0,17,45,95,7,0xe7e4d8,5);
          slab(0,11,22,45,70,4,0x7193a5,3.5);
          this.ellipsoid([0,-34,23],[18,10,3.5],0xe9dfc4);
          for(const s of sides){
            rod([-22,46*s,25],[22,46*s,25],1.37,0x849393);
            for(const t of sides){
              post(22*s,46*t,this.far?0:4,this.far?25:21,1.6);
              if(this.far)continue;
              rod([20*s,46*t,3],[23*s,46*t,3],3,0x353831,8);
              rod([23*s,46*t,3],[24*s,46*t,3],1.5,nickel,7);
            }
            if(this.far)continue;
            for(const z of [16,24])rod([23*s,-36,z],[23*s,18,z],.88,0x879792);
            for(const y of [-36,-17,1,18])post(23*s,y,12,12,.8);
          }
          break;
        case "drawers":
          slab(0,0,32,27,21,64,0x4f615e,1);
          for(let j=0;j<4;j++){
            slab(14,0,9+j*15,2,19,14,0x777f72,.48);
            slab(15,0,10+j*15,1,6,2,0x353938,.3);
          }
          break;
        case "filegroup":
          slab(0,0,31,26,63,62,0x565e58,1);
          for(const y of [-21,0,21]) for(let i=0;i<4;i++) {
            const x=i===2&&y===0?17:13;
            slab(x,y,i*15+8,(x-13)*2+1,20,14,0x7b8175,.5);
            slab(2*x-12,y,i*15+8,1,8,1.6,steel);
            slab(2*x-12,y,i*15+11,.5,5,2,0xc6be9b);
          }
          break;
        case "piano":
          slab(-8,0,34,26,82,68,0x372c28,1);
          slab(-8,0,68,28,84,3,0x29231f,1);
          slab(12,0,32,19,82,4,0x49352a,1);
          slab(12,0,35,18,77,2,0xd6ccb6);
          for(let i=0;i<34;i++) if(![2,6].includes(i%7)) slab(10,i*2.2-36,36.8,11,1.2,2,0x181613);
          for(const t of sides) post(16,t*39,0,34,2.8,0x39291f);
          break;
        case "dryer": case "washer": {
          const z=kind==="washer"?25:0;
          slab(0,0,z,33,34,49,0xc4c1b2,2);
          slab(16,0,z+16,3,32,7,0x777d79,.6);
          rod([16,-9,z+16],[19,-9,z+16],2.4,0xf3eee2,10);
          rod([16,0,z-2],[18,0,z-2],12,steel,20);
          rod([18,0,z-2],[19,0,z-2],9.8,0x26323b,20);
          break;
        }
        case "fanmotor":
          post(0,0,27,5,6.1,steel);
          post(0,0,17,11,1.7,0x79766a);
          this.ring([0,0,13],[0,0,18],10,7,0x808279,metal,12,true);
          post(0,0,10,4,11,0x586465);
          this.ellipsoid([0,0,8],[8,8,8],0x9c9c88,0,0,10,5);
          break;
        case "fanblade":
          for(const s of sides){
            rod([0,0,1],[0,s*13,1],1.1,0x4b534d);
            slab(0,23*s,1.5,10,31,1,0x92886a,3);
            slab(0,36*s,2.1,9,.9,.2,0x625847,.2);
          }
          break;
        case "intercom":
          slab(0,0,0,2.4,7,10,0x979783,.4);
          for(let i=0;i<5;i++)slab(1.2,0,1+i*.73,.2,5,.32,black,.08);
          rod([1,0,-2],[1.6,0,-2],1.1,steel);
          break;
        case "breaker":
          slab(0,0,14,14,15,28,0x56615d,.6,metal);
          slab(7,0,14,1,14,26,0x737a75,.3,metal);
          for(let j=0;j<4;j++)slab(7.6,0,4+j*1.25,.3,10,.56,0x2b3938);
          this.face([7.7,-4,15],[7.7,4,15],[7.7,0,22],null,0xb19242);
          this.face([7.73,-1,19],[7.73,1,19],[7.73,0,15],null,black);
          rod([7,4,12],[8,4,12],.8,black);
          break;
        case "extinguisher":
          post(0,0,-15,22,4.7,0x922e22);
          this.ellipsoid([0,0,7],[4.7,4.7,3.4],0x912b1c,0,metal);
          post(0,0,-10,8,4.74,0xb5aa8d);
          post(0,0,9,3,1.36,nickel);
          slab(0,2,12,1.3,8,1,black);
          rod([0,0,10],[0,-6,8],.76,black);
          rod([0,-6,8],[0,-6,-12],.75,black);
          break;
        case "desklamp":
          slab(0,0,1,12,12,2,0x575243,1);
          post(0,0,1,19,1.4,0x6f6457);
          this.ring([0,0,12],[0,0,22],8,4,0xe2c995,metal,12,true);
          break;
        case "printer":
          slab(0,0,6,22,24,12,0xb3b1a6,2);
          slab(11,0,6,1,20,4,0x282729);
          slab(16,0,5,11,16,1,0xe4ddc8);
          break;
        case "folding": case "workdesk": {
          const big=kind==="workdesk",ht=big?32:30, half=big?52:44;
          slab(0,0,ht-1.35,big?42:36,half*2,2.7,big?0x957658:0x80766a,1);
          for(const j of sides) {
            if(big){
              const y=j*(half-10);
              slab(-1,y,14.5,37,17,29,0x55564f,1);
              for(let i=0;i<3;i++){
                const z=6+i*8.8;
                slab(18,y,z,1,16,8.1,0x62645c,.42,metal);
                slab(18.7,y,z+2,.8,6,.84,0x303636,.21,metal);
              }
            }
            else for(const t of sides) rod([13*t,37*j,1],[-12*t,27*j,28],1.25,steel,6);
          }
          break;
        }
        case "desk":
          slab(0,0,31,34,62,3,0xc79769,1.7);
          for(const s of sides) for(const t of sides) post(12*s,26*t,0,29.5,1.5);
          break;
        case "landline":
          this.profile([[0,0,0,18,13,1],[0,0,3,18,13,1],[-4,0,7,9,13,1]],0x555550);
          slab(-6,0,8,3,13,2,black,1);
          for(const s of sides)slab(-6,s*5,8,6,4,4,0x252a29,1.5);
          for(let j=0;j<4;j++)for(let i=-1;i<=1;i++)slab(2+j*1.6,i*2,3.9-j*.18,1.3,1.55,.6,0xb2b3a5,.24);
          break;
        case "directory":
          slab(0,0,2.4,13.8,10,4.5,0xbfb8a1,.23);
          for(const z of [0,4.8])slab(0,0,z,14,11,.27,0xa8854d,.11);
          slab(0,0,5,7,7,.25,0x464443,.13);
          break;
        case "papers":
          for(let j=0;j<8;j++)slab(this.r(),this.r(),.32+j*.64,17,14,.6,j%2?0xaea98f:0xc7bfab,.21);
          slab(1,0,5.14,3,14.1,.11,0x76776e,.13);
          break;
        case "books":
          for(let i=0;i<8;i++) {
            const h=10+4*this.r();
            const y=2.72*i-9.5,spine=this.r()*.82;
            slab(spine,y,h/2,9,2.57,h,[0x594539,0x9f7045,0x475971,0x667251,0x6d3932,0x994e37][(i+this.variant)%6],.41);
            slab(spine+4.54,y,h*(.24+.12*this.variant),.4,2,.94,0xd8d0b4,.1);
          }
          break;
        case "mug":
          post(0,0,0,6,3,0xd9d4ca);post(0,0,6,.15,2.47,0x53382e);
          for(let j=0;j<8;j++) {
            const arc=i=>[0,2.5+2.3*Math.sin(i*.3927),3+2*Math.cos(i*.3927)];
            rod(arc(j),arc(j+1),.41,0xd9d4ca,4);
          }
          break;
        case "mouse": this.ellipsoid([0,0,1],[2.54,1.52,1.24],black);break;
        case "keyboard":
          slab(0,0,.73,8,26,1.4,steel,.4);
          for(let j=0;j<5;j++) slab(j*1.5-3,0,1.65,1.25,25,.7,black,.18);
          break;
        case "monitor": case "computer":
          slab(0,0,1,9,14,2,steel);post(0,0,1,13,1.4);
          slab(0,0,17,3,23,18,black);
          slab(1.6,0,17,.3,21,16,this.variant===1?0x2c5062:0x1b242a,.1,surface.glass);
          if(kind==="monitor"&&this.variant===1) {
            for(let i=0;i<9;i++) {
              const w=5+this.r()*12;
              this.face([1.78,-9,23-i*1.35],[1.78,-9+w,23-i*1.35],
                        [1.78,-9+w,23.39-i*1.35],[1.78,-9,23.39-i*1.35],
                        i%4===0?0xf7b469:0x67c8bd,surface.light);
            }
          }
          if(kind==="computer") slab(10,0,1,7,18,1.3,steel);
          break;
        case "trash": case "barrel": {
          const bin=kind==="trash",h=bin?38:41;
          const col=bin?0x3a625e:0x994533;
          this.ring([0,0,0],[0,0,h],bin?11:13,13,col,metal,18,true);
          for(const z of [2,10,h-10,h-1]) post(0,0,z,1.3,13.6,steel);
          if(bin) {post(0,0,h,1.2,9,black); slab(0,0,h+6,27,25,4,steel,5);}
          break;
        }
        case "case":
          slab(0,0,16,32,34,31,0x353735,1);
          for(const z of [2,25,31]) slab(0,0,z,33,35,2,steel);
          for(const m of [-1,1]) for(const n of [-1,1]) post(m*15.5,n*16.5,1,30,1,steel);
          break;
        case "lantern":
          post(0,0,0,6,6,black);
          post(0,0,6,10,4,0xffc25b);
          for(const x of [-5,5]) post(x,0,6,12,.8,steel);
          post(0,0,16,3,6,steel);post(0,0,19,2,3,black);
          break;
        case "flask":
          post(0,0,0,21,7,0x5f7277);post(0,0,5,8,7.1,0xd9d6cc);
          post(0,0,21,5,3,0x52738b);post(0,0,26,2,3.2,0x205d8a);
          break;
        case "crate": case "detail":
          slab(0,0,16,34,32,32,wood,2.5);
          for(const x of [-13,13]) slab(x,0,16,3,34,34,steel,1);
          break;
        case "shelf":
          // The atlas places the individual book rows; do not fill every
          // shelf a second time or conceal the gaps between collections.
          slab(-8.25,0,48,1.1,63,94,0x675341,.22);
          slab(0,0,3.35,17.6,64,6.7,0x6a5036,.36);
          slab(0,0,93,17.6,64,6,0x886445,.35);
          for(const y of sides)slab(0,31.3*y,48,17.6,1.4,96,0x886142,.35);
          for(const h of [23.8,40.5,57.1,73.7])slab(0,0,h-.5,17.6,63,1,0xa6865d,.2);
          break;
        case "umbrella":
          post(0,0,0,9,15);post(0,0,0,100,1.6);
          for(let i=0;i<12;i++) {
            const u=pol(TAU*i/12,66,81),v=pol(TAU*(i+1)/12,66,81);
            this.face([0,0,101],u,v,null,i%2===0?0xc73b2d:0xeddebc);
            rod([0,0,97],u,.8,nickel);
          }
          break;
        case "sign":
          post(0,0,0,95,2,nickel);
          this.ring([-1,0,90],[1,0,90],19,19,0xd94037,0,20,true);
          for(const s of sides) slab(s*1.3,0,90,1,27,6,0xffefc8,.2);
          break;
        case "fence":
          for(let x=-64;x<=64;x+=8) post(x,0,0,75,Math.abs(x)===64?2.2:.82);
          for(const z of [9,62]) rod([-64,0,z],[64,0,z],1.85);
          break;
        case "roadblock":
          for(const s of sides) {
            rod([39*s,-15,0],[39*s,0,44],2.7);
            rod([39*s,15,0],[39*s,0,44],2.7);
          }
          slab(0,0,35,94,6,12,0xfff1d7);
          for(let i=-4;i<=4;i++) slab(10*i,0,35,5,6.2,12,0xd8432b);
          post(0,0,41,3,6,steel);
          this.ring([0,0,44],[0,0,51],4.5,4,0xff6620,surface.light,12,true);
          this.ellipsoid([0,0,51],[4,4,1.8],0xffad42,0,surface.light);
          break;
        case "cart":
          for(const s of sides) {
            rod([-20,s*11,8],[20,s*11,8],1.5);
            rod([-20,s*11,8],[-25,s*11,41],1.25);
            for(let j=0;j<4;j++) rod([-18,s*11,21+j*5],[20,s*11,21+j*5],.8,nickel);
            for(const x of [-16,16]) this.rod([x,s*10,4],[x,s*13,4],4,black,10);
          }
          rod([-25,-11,41],[-25,11,41],2.1,0xb04b41);
          slab(0,0,20,40,23,2,nickel);break;
        default: break;
      }
    }
  }
  return class CampusPropsRenderer {
    static vertex=`
    layout(location=4) in vec4 pigment;
    layout(location=5) in vec4 pose;
    layout(location=6) in vec4 rotation;
    uniform float propPass;
    vec2 rotateXY(vec2 p) {return vec2(p.x*rotation.x-p.y*rotation.y,p.y*rotation.x+p.x*rotation.y);}
    vec3 instancePosition(vec3 v) {return pose.xyz+vec3(rotateXY(v.xy),v.z)*pose.w;}
    `;
    constructor(gl,props,opts={}) {
      this.gl=gl;
      this.opts={maxDistance:5400,...opts};
      this.groups=new Map();
      if(!props.length) return;
      this.atlas=opts.shared?.atlas??foliageAtlas(gl);
      this.fleet=opts.shared?.fleet??fleetAtlas(gl);
      for(const [k,x,y,z,degrees=0,scale=1] of props) {
        const kind=({bin:"trash",pot:"plant",barrier:"roadblock",sedan:"car"})[k]||k;
        if(kind==="glass") continue;
        const b=stock[kind], proto=b?b[0]:kind;
        const tree=trees.has(proto),plant=groundPlants.has(proto),wire=wires.has(proto);
        const variable=tree||plant||["car","hatchback","suv","van","bike","rock","rubble","refuse",
                                     "board","bag","books","monitor"].includes(proto);
        // Stable material variants even when another group is loaded first.
        const r=rand(Math.imul(Math.round(x*3),1836311903)^Math.imul(Math.round(y*3),943891)^Math.round(z*11));
        const variant=variable?Math.floor(r()*4):0;
        const id=kind+"."+variant;
        if(!this.groups.has(id)){
          const radius=b?Math.hypot(...[1,2,3].map(j=>Math.max(Math.abs(b[j]),Math.abs(b[j+3])))):kind==="arena"?1800:kind.startsWith("w_")?216:kind.startsWith("h_")?350:108;
          const large=major.has(proto);
          const range=large||tree||wire?Infinity:kind.startsWith("w_")?5100:kind.startsWith("h_")?1880:plant?3500:Math.min(3600,Math.max(825,radius*42));
          const transition=tree?1320:plant?860:wire?1500:1750;
          this.groups.set(id,{kind,proto,variant,tree,plant,wire,large,radius,range,transition,rows:[],models:[]});
        }
        const a=degrees*TAU/360;
        this.groups.get(id).rows.push([x,y,z,scale,Math.cos(a),Math.sin(a),kind==="arena"?1:.89+.22*r(),0]);
      }
      for(const group of this.groups.values()) {
        const {kind,proto,variant,tree,plant,wire,rows}=group;
        const tiers=tree?3:plant||wire||["bike","hatchback","car","alarmcar","screen256","yardbox","skipbin",
                       "suv","pickup","delivery","van","bus","ambulance","lamp","trauma","generator",
                       "supplyhumvee","cloth256","woodstack","waterrack","sandbag","bed","shroud",
                       "stands","truss128","truss256","truss320","curb128"].includes(proto)?2:1;
        for(let far=0;far<tiers;far++) {
          const mesh=new Mesh(kind,variant,far).data;
          if(!mesh.length) continue;
          const vao=gl.createVertexArray();
          gl.bindVertexArray(vao);
          const geometry=gl.createBuffer();
          gl.bindBuffer(gl.ARRAY_BUFFER,geometry);
          gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(mesh),gl.STATIC_DRAW);
          for(const [index,size,first] of [[0,3,0],[1,2,3],[2,3,5],[3,1,8],[4,4,9]]) {
            gl.enableVertexAttribArray(index);
            gl.vertexAttribPointer(index,size,gl.FLOAT,false,52,4*first);
          }
          const instances=gl.createBuffer(),data=new Float32Array(rows.length*8);
          gl.bindBuffer(gl.ARRAY_BUFFER,instances);
          gl.bufferData(gl.ARRAY_BUFFER,data.byteLength,gl.DYNAMIC_DRAW);
          for(const index of [5,6]) {
            gl.enableVertexAttribArray(index);
            gl.vertexAttribPointer(index,4,gl.FLOAT,false,32,(index-5)*16);
            gl.vertexAttribDivisor(index,1);
          }
          group.models.push({vao,instances,geometry,count:mesh.length/13,data});
        }
      }
      gl.bindVertexArray(null);
    }
    dispose() {
      const gl=this.gl;
      for (const {models} of this.groups.values()) for(const m of models) {
        gl.deleteBuffer(m.geometry);gl.deleteBuffer(m.instances);gl.deleteVertexArray(m.vao);
      }
      if(!this.opts.shared && this.atlas){gl.deleteTexture(this.atlas);gl.deleteTexture(this.fleet);}
      this.groups.clear();
    }
    draw(program,shadow,camera={},opts={}) {
      if(!this.groups.size) return;
      camera??={};
      const gl=this.gl;
      const uniform=gl.getUniformLocation(program,"propPass");
      gl.uniform1f(uniform,1);
      if(!shadow) {
        gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,this.fleet);
        gl.uniform1i(gl.getUniformLocation(program,"fleet"),4);
        gl.activeTexture(gl.TEXTURE0);
      }
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D,this.atlas);
      gl.disable(gl.CULL_FACE);
      const overview=!!camera.overview, mapMode=overview||shadow&&!camera.eye;
      const maxDist=opts.maxDistance??camera.maxDistance??this.opts.maxDistance;
      const {eye,forward,right,up,span=1,aspect=1}=camera;
      const horizontal=span*aspect, ax=Math.hypot(1,horizontal), ay=Math.hypot(1,span);
      for(const {rows,models,tree,kind,large,radius,range,transition} of this.groups.values()) {
        if(!models.length)continue;
        for(const m of models)m.active=0;
        if(mapMode&&(!large&&!tree || kind==="snag"))continue;
        const limit=Math.min(maxDist,range);
        for(const row of rows) {
          if(!row[3] || (shadow && (kind==="fuelCan" || kind==="fuelTick")))continue;
          let tier=mapMode?models.length-1:0;
          if(!mapMode&&eye) {
            const x=row[0]-eye[0],y=row[1]-eye[1],z=row[2]-eye[2];
            const dist2=x*x+y*y+z*z;
            if(dist2>limit*limit)continue;
            if(!shadow && forward && right && up){
              const size=radius*row[3],depth=x*forward[0]+y*forward[1]+z*forward[2];
              if(depth < -size ||
                 Math.abs(x*right[0]+y*right[1]+z*right[2])>depth*horizontal+size*ax ||
                 Math.abs(x*up[0]+y*up[1]+z*up[2])>depth*span+size*ay)continue;
            }
            if(models.length>1&&(shadow||dist2>transition*transition))tier=1;
          }
          const m=models[tier]||models[0];
          m.data.set(row,m.active*8);
          m.active++;
        }
        for(const m of models) if(m.active) {
          gl.bindVertexArray(m.vao);
          gl.bindBuffer(gl.ARRAY_BUFFER,m.instances);
          gl.bufferSubData(gl.ARRAY_BUFFER,0,m.data,0,m.active*8);
          gl.drawArraysInstanced(gl.TRIANGLES,0,m.count,m.active);
        }
      }
      gl.bindVertexArray(null);
      gl.uniform1f(uniform,0);
    }
  };
})();
