#include <Python.h>

#if defined(__SSE__) || defined(_M_X64) || (defined(_M_IX86_FP) && _M_IX86_FP >= 1)
#define DAZ_HAS_SSE
#include <xmmintrin.h>
#endif

static PyObject* set_daz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  mxcsr |= (1<<6);
  _mm_setcsr(mxcsr);
#endif
  Py_INCREF(Py_None);
  return Py_None;
}

static PyObject* set_ftz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  mxcsr |= (1<<15);
  _mm_setcsr(mxcsr);
#endif
  Py_INCREF(Py_None);
  return Py_None;
}

static PyObject* get_daz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  if((1<<6)&mxcsr)
    Py_RETURN_TRUE;
#endif
  Py_RETURN_FALSE;
}

static PyObject* get_ftz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  if((1<<15)&mxcsr)
    Py_RETURN_TRUE;
#endif
  Py_RETURN_FALSE;
}

static PyObject* unset_daz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  mxcsr &= ~(1<<6);
  _mm_setcsr(mxcsr);
#endif
  Py_INCREF(Py_None);
  return Py_None;
}

static PyObject* unset_ftz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  mxcsr &= ~(1<<15);
  _mm_setcsr(mxcsr);
#endif
  Py_INCREF(Py_None);
  return Py_None;
}

static PyMethodDef methods[] = {
  {"set_ftz", set_ftz, METH_NOARGS, 0},
  {"set_daz", set_daz, METH_NOARGS, 0},
  {"get_ftz", get_ftz, METH_NOARGS, 0},
  {"get_daz", get_daz, METH_NOARGS, 0},
  {"unset_ftz", unset_ftz, METH_NOARGS, 0},
  {"unset_daz", unset_daz, METH_NOARGS, 0},
  {NULL, NULL, 0, NULL}
};


#if PY_MAJOR_VERSION >= 3
static struct PyModuleDef module = {
  PyModuleDef_HEAD_INIT,
  "_core",
  NULL,
  -1,
  methods,
  NULL,
  NULL,
  NULL
};

PyMODINIT_FUNC PyInit__core(void)
{
  return PyModule_Create(&module);
}
#else
PyMODINIT_FUNC init_core(void)
{
  Py_InitModule("_core", methods);
}
#endif
