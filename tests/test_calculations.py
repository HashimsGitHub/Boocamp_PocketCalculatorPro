"""Smoke-test all 118 formulas and known answers from the notebook."""
import unittest
import math as m
import matplotlib.pyplot as plt
from calculations import registry, calculate, G
from visualizations import formula_plot, surface, projectile_3d, trig_plot, PLOT_OPTIONS

def run_tests(check_plots=True):
    checks=0
    for subject, formulas in registry.items():
        for name,spec in formulas.items():
            try:
                info=calculate(subject,name)
                assert info['result'] is not None
                if check_plots and info['plot']:
                    fig=formula_plot(info)
                    assert fig is not None
                    plt.close(fig)
                checks+=1
            except Exception as ex:
                raise AssertionError(f'{subject} / {name}: {ex}') from ex
    def result(subject,name,**v): return calculate(subject,name,**v)['result']
    def close(a,b): assert m.isclose(float(a),b,rel_tol=1e-8,abs_tol=1e-8),(a,b)
    close(result('Trigonometry','Sine',a=30),.5)
    close(result('Trigonometry','Tangent',a=45),1)
    close(result('Trigonometry','Pythagorean identity',a=123),1)
    close(result('Trigonometry','Right triangle solver',h=10,a=30)['opposite (m)'],5)
    close(result('Algebra and geometry','Pythagoras theorem',a=3,b=4),5)
    assert set(result('Algebra and geometry','Quadratic equation',a=1,b=-5,c=6)['roots'])=={2,3}
    close(result('Algebra and geometry','Simultaneous equations',a=2,b=1,c=5,d=1,e=-1,f=1)['x'],2)
    close(result('Motion and mechanics','Newton second law',mass=5,a=2),10)
    close(result('Motion and mechanics','SUVAT: displacement',u=0,a=2,t=5),25)
    close(result('Motion and mechanics','Projectile motion',v=20,a=45)['range (m)'],400/G)
    close(result('Electricity, waves and optics','Ohm law: current',v=12,r=6),2)
    close(result('Electricity, waves and optics','Resistors in parallel',text='6,6'),3)
    close(result('Thermal physics and chemistry','Celsius to Kelvin',c=0),273.15)
    close(result('Statistics and probability','Mean',text='1,2,3'),2)
    close(result('Statistics and probability','Combinations',n=5,r=2),10)
    close(result('Calculus (extension)','Definite integral (signed area)',a=1,b=0,c=0,l=0,h=3),9)
    invalid=[('Trigonometry','Tangent',dict(a=90)),('Motion and mechanics','Average speed',dict(t=0)),('Algebra and geometry','Quadratic equation',dict(a=0)),('Electricity, waves and optics','Resistors in parallel',dict(text='0,5')),('Thermal physics and chemistry','Celsius to Kelvin',dict(c=-300)),('Statistics and probability','Probability',dict(a=7,b=6))]
    for subject,name,kwargs in invalid:
        try: result(subject,name,**kwargs)
        except (ValueError,ArithmeticError): pass
        else: raise AssertionError('Expected invalid input: '+name)
    for kind in ['Trigonometric surface','Paraboloid','Gaussian','Sphere','Cone','Cylinder']:
        fig=surface(kind)
        if isinstance(fig,plt.Figure): plt.close(fig)
    fig=projectile_3d()
    if isinstance(fig,plt.Figure): plt.close(fig)
    print(f'PASS: {checks} formula smoke tests, 16 known-answer checks, 6 invalid-input checks, 7 surface/trajectory plot checks.')

class TestCalculations(unittest.TestCase):
    def test_formula_count(self):
        self.assertEqual(sum(map(len, registry.values())), 118)
    def test_notebook_regression_suite(self):
        run_tests()
    def test_all_visualizations_static_and_interactive(self):
        for kind in PLOT_OPTIONS:
            with self.subTest(plot=kind):
                if kind == "Sine, cosine and tangent":
                    fig=trig_plot()
                    self.assertTrue(fig.axes)
                    plt.close(fig)
                else:
                    factory = projectile_3d if kind == "3D projectile" else lambda **kw: surface(kind, **kw)
                    fig = factory(interactive=False)
                    self.assertTrue(fig.axes)
                    plt.close(fig)
                    fig = factory(interactive=True)
                    self.assertTrue(fig.data)

if __name__ == "__main__":
    unittest.main()
