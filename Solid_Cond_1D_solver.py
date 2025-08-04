import numpy as np
import Parameter_control as pcon
from math import pi
from enum import Enum

class wall_type(Enum):
    plate = 0
    cylinder = 1
    Temp_BC = 10
    Heatflux_BC = 11
    Convective_BC = 12
    Gap_BC = 13
    Uniform_dist = 20
    Custom_dist = 21
    @classmethod
    def from_string(cls, s:str):
        key = s.strip().lower()
        aliases = {
            "p": cls.plate,
            "pla": cls.plate,
            "plate": cls.plate,
            "c": cls.cylinder,
            "cyl": cls.cylinder,
            "cylinder": cls.cylinder,
            "T": cls.Temp_BC,
            "T_bc": cls.Temp_BC,
            "q": cls.Heatflux_BC,
            "q_bc": cls.Heatflux_BC,
            "c": cls.Convective_BC,
            "c_bc": cls.Convective_BC,
            "g": cls.Gap_BC,
            "g_bc": cls.Gap_BC,
            "uniform": cls.Uniform_dist,
            "custom": cls.Custom_dist
            }
        if key in aliases:
            return aliases[key]
        raise ValueError(f"Invalid Wall Geometry Shape: {s}")

class FEM_1D:
    def __init__(self, w_inputs):        
        # Wall Name
        self.name = w_inputs.get("name","noname")
        # Number of z-dir element
        self.x0 = w_inputs.get("x0",0.0)
        self.x_geo = w_inputs.get("x_geo",[10, 0.1, 300.0, "sus304"])
        # Number of z-dir element
        self.z_geo = w_inputs.get("z_geo",[30, 1])
        # Number of geometry
        self.shape = w_inputs.get("shape","cyl")
        self.shape = wall_type.from_string(self.shape)
        # Inner Boundary Condition
        self.i_bc = w_inputs.get("in_BC",["T_bc",300.0])
        self.i_bc[0] = wall_type.from_string(self.i_bc[0])
        # Outer Boundary Condition
        self.o_bc = w_inputs.get("out_BC","T_bc")
        self.o_bc[0] = wall_type.from_string(self.o_bc[0])
        # Surface multiplier
        self.Amult = w_inputs.get("Amult",1.0)
        
        # qqq distribution
        self.qqq_info = w_inputs.get("qqq_info",["uniform", 1.0])
        self.qqq_dist = w_inputs.get("qqq_dist",[])
        self.theta = w_inputs.get("theta",0.5)
                 
    def set_geometry(self, x0, x, z):
        x_pos = [x0]
        T_pos = []
        m_pos = []
        x_center = []
        Nl_x = 0
        ll_x = 0
        dVl = []
        dVr = []
        
        # x direction node allocation
        for Nr_x, lr_x, T_x, m_x in x:
            Ne_x = Nr_x-Nl_x
            le_x = lr_x - ll_x
            dx = le_x / Ne_x
            for _ in range(Ne_x):
                x_pos.append(x_pos[-1]+dx)
                T_pos.append(T_x)
                m_pos.append(m_x)
            
            Nl_x = Nr_x
            ll_x = lr_x
        
        dz_vec = []
        
        # z direction node allocation
        for Nr_z, lr_z in z:
            dz_vec.append([lr_z/Nr_z*self.Amult]*Nr_z)
        
        for i in range(len(x_pos)-1):
            if self.shape == wall_type.plate:
                dVl.append(x_pos[i+1]-center)
                dVr.append(center - x_pos[i])
                x_center.append(1.0)
                Xi = 1.0
                Xo = 1.0
            elif self.shape == wall_type.cylinder:
                dVl.append(0.5*(x_pos[i+1]**2-center**2))
                dVr.append(0.5*(center**2 - x_pos[i]**2))
                center = 0.5*(x_pos[i]+x_pos[i+1])
                x_center.append(center)
                Xi = x_pos[0]
                Xo = x_pos[-1]
        
        return x_pos, T_pos, m_pos, Xi, Xo, x_center, dVl, dVr, dz_vec
    
    def qqq_distribution(self, x_pos, x_center, z_pos, z_center):
        for j, z in enumerate(z_center):            
            if j == len(z_center):
                dz = z_pos[-1] - z
            else:
                dz = z-z_pos[j]
                
            for i, x in enumerate(x_center):
                if i == len(x_center):
                    dvol = dz*pi*(x_pos[-1]**2-x**2)
                else:
                    dvol = dz*pi*(x**2-x_pos[i]**2)
            
            dv_mat = 
        if self.qqq_info[0] == wall_type.Uniform_dist:
        
            
                    
            self.qqq_info[1] = 
            
        qqq_dist_norm = np.array(self.qqq_dist) / np.sum(self.qqq_dist)
        
    def set_element_matrix(self, x_pos, T_mat, m_mat, Xi, Xo, x_center, dVl, dVr, dz_vec):
        theta = self.theta
        
        wi = len(x_pos)
        
        for j, dz in enumerate(dz_vec):
            
            C_mat = np.zeros((len(x_pos), len(x_pos)))
            f_src = np.zeros(len(x_pos),1)
            
            if self.shape == wall_type.plate:
                ksi = 1.0*dz
            elif self.shape == wall_type.cylinder:
                ksi = 2.0*pi*dz
            
            
            for i, x in enumerate(x_pos[1:-1]):
                rCp = self.shape_function(x_pos[i-1], x_pos[i], x_pos[i+1]) # rCp 값들
                kk = self.shape_function(x_pos[i-1], x_pos[i], x_pos[i+1]) # k 값들
                
                C_mat[i,i-1] = -theta*ksi*self.Amult*kk[i-1]*x_center[i-1]/(x-x_pos[i-1])
                ai = C_mat[i,i-1]
                C_mat[i,i+1] = -theta*ksi*self.Amult*kk[i]*x_center[i]/(x_pos[i+1]-x)
                ci = C_mat[i,i+1]
                C_mat[i,i] = ksi*(rCp[i-1]*dVl[i-1]+rCp[i]*dVr[i])/pcon.dt_wall-ai-ci
                
                f_src[i]  = ksi*(rCp[i-1]*dVl[i-1]+rCp[i]*dVr[i])/pcon.dt_wall*T_mat[i,j]
                f_src[i] += (1-theta)/theta*(-ai*T_mat[i-1,j]+(ai+ci)*T_mat[i,j]-ci*T_mat[i+1,j])
                f_src[i] += ksi*(qV[j-1]*dVl[j-1]+qV[j]*dVr[j])
                
            #------------------------------------------------------------------#
            #        Inner Boundary Condition (Left Boundary Condition)        #
            #------------------------------------------------------------------#
            C_mat[0,1] = -theta*ksi*self.Amult*kk[0]*x_center[0]/(x_pos[1]-x_pos[0])
            C_mat[0,0] = ksi*(rCp[0]*dVr[0])/pcon.dt_wall-C_mat[0,1]
            f_src[0] = ksi*(rCp[0]*dVr[0])/pcon.dt_wall*T_mat[0,j]
            
            if self.i_bc[0] == wall_type.Temp_BC:
                f_src[0] -= C_mat[0,1]*T_mat[0,j]
                f_src[1] -= C_mat[1,0]*T_mat[0,j]
                C_mat[0,1] = 0.0
                C_mat[1,0] = 0.0
            elif self.i_bc[0] == wall_type.Heatflux_BC:
                f_src[0] += self.q_fix[j]*ksi*Xi
            else:
                f_src[0] += (1-theta)/theta*C_mat[0,1]*(T_mat[0,j]-T_mat[1,j])
                f_src[0] += ksi*(qV[j]*dVr[j])
            
            #------------------------------------------------------------------#
            #       Outer Boundary Condition (Right Boundary Condition)        #
            #------------------------------------------------------------------#
            C_mat[wi,wi-1] = -theta*ksi*self.Amult*kk[wi-1]*x_center[wi-1]/(x[wi]-x_pos[wi-1])
            C_mat[wi,wi] = ksi*(rCp[wi-1]*dVl[wi-1]+rCp[wi-1]*dVr[wi-1])/pcon.dt_wall-C_mat[wi,wi-1]
            
            f_src[wi]  = ksi*(rCp[wi-1]*dVl[wi-1])/pcon.dt_wall*T_mat[wi,j]
            
            if self.o_bc[0] == wall_type.Temp_BC:
                f_src[wi] -= C_mat[wi,wi-1]*T_mat[wi,j]
                f_src[wi-1] -= C_mat[wi-1,wi]*T_mat[0,j]
                C_mat[wi-1,wi] = 0.0
                C_mat[wi,wi-1] = 0.0
            # 여기까지 수정
            elif self.o_bc[0] == wall_type.Heatflux_BC:
                f_src[wi] += self.q_fix[j]*ksi*Xo
            else:
                f_src[wi] += (1-theta)/theta*C*(T_mat[i-1,j]-T_mat[i,j])
                f_src[wi] += ksi*(qV[j-1]*dVl[j-1]+qV[j]*dVr[j])
                        
                    