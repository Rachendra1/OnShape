// Wax seal stamp, modelled on a classic turned-handle seal.
// Two printed parts plus a pin: HEAD (the seal face) and HANDLE.
// Render a part with:  openscad -D 'part="head"' -o head.stl stamp.scad

part = "assembly";      // "assembly", "head", "handle", "pin", "wax"
head_stl = "";          // e.g. "build/skull_C_head.stl" to show the 3D skull head in the assembly

/* ---------- main sizes (mm) ---------- */
face_d      = 30;       // seal face diameter
head_h      = 20;       // height of the round head
face_depth  = 1.2;      // engraving depth into the face
rim_w       = 1.6;      // raised border ring width (in the wax)
pin_d       = 8;        // joining pin
head_pin   = 8;         // pin socket depth in the head
handle_pin = 10;        // pin socket depth in the handle
pin_len    = head_pin + handle_pin - 0.6;  // a little short so the joint closes fully
fit         = 0.25;     // radial clearance for the pin holes

$fn = 96;

/* ---------- handle profile: [radius, height] from photo ---------- */
// z = 0 is the bottom of the handle, where it sits on the head.
handle_pts = [
  [14.0, 0], [14.2, 4], [13.8, 6.5], [12.5, 8.5], [10.0, 10.2], [7.5, 11.8], [6.6, 13.6],
  [6.6, 16],  [7.4, 22], [8.4, 30], [8.9, 40], [8.7, 49], [7.8, 56],
  [6.8, 60.5], [6.8, 62.3],
  // gold ring 1
  [8.5, 62.6], [8.6, 65.8], [8.3, 66.4],
  // knob
  [9.6, 67.4], [10.7, 71.5], [10.5, 75.5], [9.2, 78.6], [7.2, 80.6],
  // gold ring 2
  [7.6, 81.0], [7.4, 84.0], [6.4, 86.0],
  // finial
  [4.4, 86.4], [4.0, 89.0], [3.0, 91.4], [1.6, 92.6], [0, 93.0]
];

// Catmull-Rom smoothing so the turned shape reads as curves.
function cr(p0,p1,p2,p3,t) =
  0.5*((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t*t + (-p0+3*p1-3*p2+p3)*t*t*t);
function smooth(pts, n=6) = [
  for (i=[0:len(pts)-2]) for (k=[0:n-1])
    let(p0=pts[max(i-1,0)], p1=pts[i], p2=pts[i+1], p3=pts[min(i+2,len(pts)-1)])
    cr(p0,p1,p2,p3,k/n),
  pts[len(pts)-1]
];

module handle() {
  difference() {
    rotate_extrude() polygon(concat([[0,0]], smooth(handle_pts)));
    translate([0,0,-0.01]) cylinder(d=pin_d+2*fit, h=handle_pin);
  }
}

/* ---------- seal design (2D) ----------
   Draw it the way it should READ IN THE WAX. The code mirrors it.
   Shapes in design() end up RAISED in the wax. */
module design() {
  skull();
}

// Generic skull. Drawn as a half outline and mirrored, ~17 x 20 mm.
skull_half = [
  [0,10],[3,9.8],[5.5,9],[7.3,7.5],[8.3,5.5],[8.6,3],[8.3,0.6],[7.7,-0.8],
  [8.0,-2.0],[7.2,-3.4],[5.6,-4.0],[4.8,-4.4],[4.5,-5.9],[0,-5.9]];
jaw_half = [[0,-6.5],[4.5,-6.5],[4.9,-7.4],[4.3,-8.9],[2.6,-9.8],[0,-10.1]];
function full(h) = let(sm = smooth(h, 5)) concat(sm, [for (i=[len(sm)-1:-1:0]) [-sm[i][0], sm[i][1]]]);

module skull() {
  difference() {
    union() { polygon(full(skull_half)); polygon(full(jaw_half)); }
    // eye sockets
    for (s=[-1,1]) translate([s*3.5,0.6]) rotate(s*-10)
      offset(r=1.2) square([2.6,2.0], center=true);
    // nose: upside-down heart
    translate([0,-2.9]) union() {
      polygon([[-1.15,0.2],[1.15,0.2],[0,2.4]]);
      for (s=[-1,1]) translate([s*0.55,0.15]) circle(d=1.2, $fn=24);
    }
    // gaps between teeth, upper and lower rows
    for (x=[-3.0:1.5:3.0]) {
      translate([x,-5.3]) square([0.6,1.4], center=true);
      translate([x,-7.0]) square([0.6,1.3], center=true);
    }
  }
}

module border() {          // raised ring around the edge, plus a dotted inner ring
  difference() { circle(d=face_d-0.8); circle(d=face_d-0.8-2*rim_w); }
  r = face_d/2 - 0.4 - rim_w - 1.3;
  for (a=[0:360/36:359]) rotate(a) translate([r,0]) circle(d=0.9, $fn=16);
}

module head() {
  difference() {
    union() {
      cylinder(d=face_d, h=head_h-1);
      translate([0,0,head_h-1]) cylinder(d1=face_d, d2=face_d-1.2, h=1); // edge chamfer
    }
    // engraving: what is raised in the wax is cut into the stamp, mirrored
    translate([0,0,head_h-face_depth]) linear_extrude(face_depth+0.1)
      mirror([1,0]) { design(); border(); }
    // pin hole in the back
    translate([0,0,-0.01]) cylinder(d=pin_d+2*fit, h=head_pin);
  }
}

module ring_bands() {  // only used to colour the preview
  for (b=[[62.4,66.3],[80.8,86.1]]) translate([0,0,b[0]]) cylinder(r=20, h=b[1]-b[0]);
}

module black_bands() {
  for (b=[[-1,62.4],[66.3,80.8],[86.1,100]]) translate([0,0,b[0]]) cylinder(r=20, h=b[1]-b[0]);
}

module pin() {   // small chamfers so it starts easily into the sockets
  cylinder(d1=pin_d-1, d2=pin_d, h=0.5, $fn=48);
  translate([0,0,0.5]) cylinder(d=pin_d, h=pin_len-1, $fn=48);
  translate([0,0,pin_len-0.5]) cylinder(d1=pin_d, d2=pin_d-1, h=0.5, $fn=48);
}

// Approximate wax impression, for previewing the design.
module wax() {
  color("darkred") {
    linear_extrude(1.5) offset(r=3) offset(delta=-3) circle(d=face_d+8, $fn=14);
    translate([0,0,1.5]) linear_extrude(face_depth) { design(); border(); }
  }
}

if (part=="head") head();
else if (part=="handle") handle();
else if (part=="pin") pin();
else if (part=="wax") wax();
else if (part=="design2d") { design(); border(); }
else {
  // face down, as it is used
  color("goldenrod") translate([0,0,head_h]) mirror([0,0,1])
    if (head_stl != "") import(head_stl); else head();
  translate([0,0,head_h]) {
    color([0.1,0.1,0.1]) render() intersection() { handle(); black_bands(); }
    color("goldenrod")   render() intersection() { handle(); ring_bands(); }
  }
}
