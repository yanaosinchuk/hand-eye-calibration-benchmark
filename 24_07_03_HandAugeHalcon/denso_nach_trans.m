%% Umrechnen der Denso-Position aus Eulerwinkel in eine homogene Matrix
pi = 4*atan(1.0)
x = 272.5728
y = -33.56507
z = 454.2077
rx = 177.0945/180*pi
ry = 5.452477/180*pi
rz = 33.21413/180*pi

R = eul2rotm([rz ry rx],"ZYX")

% Orientierungsvektor (y-Achse des Tool-Systems
vo = [.5511059	-.8329094	5.044049E-02]'
% Annäherungsvektor (z-Achse des Tools)
va = [-.0516437	-9.437867E-02	-.9941959]'
% Tool-X-Achse
vx = cross(vo,va)

rTt = [R [x; y; z]; 0 0 0 1]
tTr = inv(rTt)