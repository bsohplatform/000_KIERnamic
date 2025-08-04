
class Sol_param:
    def __init__(self, sol_inputs):
        self.dt_wall = sol_inputs.get("dt",0.001)