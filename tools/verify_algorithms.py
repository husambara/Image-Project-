"""Known matrices, numerical OpenCV comparisons and FFT invariants."""
import unittest
import numpy as np
import cv2
from PIL import Image
from tools.algorithms.gamma_transform import gamma_transform
from tools.algorithms.contrast_stretch import contrast_stretch
from tools.algorithms.histogram_equalization import histogram_equalization
from tools.algorithms.spatial_filters import *
from tools.algorithms.frequency_filters import ideal_filter, signed_display
from tools.generate_degradations import make_variants
from tools.pipeline import process_pipeline
from tools.algorithms.pixel_neighborhood import intensity_adjacency


class AlgorithmTests(unittest.TestCase):
    def setUp(self):
        self.gray=np.random.default_rng(1).integers(0,256,(31,32),dtype=np.uint8)
        self.constant=np.full((5,7),80,dtype=np.uint8)

    def test_gamma(self):
        np.testing.assert_array_equal(gamma_transform(self.gray,1),self.gray)
        self.assertTrue((gamma_transform(self.gray,.5)>=self.gray).all())
        self.assertTrue((gamma_transform(self.gray,2)<=self.gray).all())
        with self.assertRaises(ValueError):gamma_transform(self.gray,0)

    def test_stretch(self):
        a=np.array([[50,75,100,125],[150,175,200,225]],dtype=np.uint8)
        np.testing.assert_array_equal(contrast_stretch(a),[[0,36,73,109],[146,182,219,255]])
        np.testing.assert_array_equal(contrast_stretch(self.constant),self.constant)

    def test_histogram_equalization(self):
        a=np.array([[10,10,20],[30,30,30]],dtype=np.uint8)
        np.testing.assert_array_equal(histogram_equalization(a),[[0,0,64],[255,255,255]])
        np.testing.assert_array_equal(histogram_equalization(self.constant),self.constant)
        self.assertLessEqual(np.abs(histogram_equalization(self.gray).astype(int)-cv2.equalizeHist(self.gray)).max(),1)

    def test_mean_hand(self):
        a=np.arange(1,10,dtype=np.uint8).reshape(3,3)
        out=mean_filter(a)
        self.assertAlmostEqual(out[1,1],5)
        self.assertAlmostEqual(out[0,0],21/9)
        np.testing.assert_allclose(mean_filter(self.constant,7),self.constant)

    def test_convolution_flip(self):
        a=np.arange(9,dtype=np.uint8).reshape(3,3)
        k=np.zeros((3,3));k[0,1]=1
        self.assertEqual(convolve(a,k)[1,1],7)

    def test_kernel(self):
        for n,s in ((3,.8),(5,1.2),(7,1.6)):
            k=gaussian_kernel(n,s)
            self.assertAlmostEqual(k.sum(),1)
            np.testing.assert_allclose(k,k[::-1,::-1])
            np.testing.assert_allclose(gaussian_filter(self.constant,n,s),self.constant)
        with self.assertRaises(ValueError):mean_kernel(4)
        with self.assertRaises(ValueError):gaussian_kernel(3,0)

    def test_median_impulse(self):
        a=self.constant.copy();a[2,3]=255
        np.testing.assert_array_equal(median_filter(a),self.constant)

    def test_opencv_reference(self):
        a=self.gray
        for n,s in ((3,.8),(5,1.2),(7,1.6)):
            np.testing.assert_allclose(mean_filter(a,n),cv2.filter2D(a.astype(float),-1,mean_kernel(n),borderType=cv2.BORDER_REPLICATE),atol=1e-8)
            np.testing.assert_array_equal(median_filter(a,n),cv2.medianBlur(a,n))
            np.testing.assert_allclose(gaussian_filter(a,n,s),cv2.GaussianBlur(a.astype(float),(n,n),s,borderType=cv2.BORDER_REPLICATE),atol=1e-8)

    def test_frequency(self):
        for image in (self.constant,self.gray,self.gray[:30,:31]):
            low,*_=ideal_filter(image,.1);high,*_=ideal_filter(image,.1,True)
            np.testing.assert_allclose(low+high,image,atol=1e-9)
        np.testing.assert_allclose(ideal_filter(self.constant,.1)[0],self.constant)
        np.testing.assert_allclose(ideal_filter(self.constant,.1,True)[0],0,atol=1e-9)
        self.assertEqual(signed_display(np.zeros((2,2)))[0,0],128)
        with self.assertRaises(ValueError):ideal_filter(self.gray,0)

    def test_degradation_reproducible(self):
        first=make_variants(Image.fromarray(self.gray),"test")
        second=make_variants(Image.fromarray(self.gray),"test")
        self.assertEqual(len(first),4)
        for a,b in zip(first,second):
            self.assertEqual(a[:3],b[:3])
            np.testing.assert_array_equal(np.array(a[3]),np.array(b[3]))

    def test_intensity_adjacency(self):
        a=np.arange(9,dtype=np.uint8).reshape(3,3)
        result=intensity_adjacency(a,1,1,{1,4,5,8})
        self.assertEqual([p['value'] for p in result['adjacent_4']],[1,5])
        self.assertEqual([p['value'] for p in result['adjacent_8']],[1,5,8])
        self.assertEqual(intensity_adjacency(a,1,1,{1,5})['adjacent_4'],[])

    def test_pipeline(self):
        config={"stages":[{"method":"median","size":3},{"method":"gamma","gamma":0.5}]}
        result,stages=process_pipeline(self.gray,config)
        self.assertEqual(result.shape,self.gray.shape)
        self.assertEqual(result.dtype,np.uint8)
        self.assertEqual(len(stages),2)

if __name__=="__main__":
    unittest.main()
