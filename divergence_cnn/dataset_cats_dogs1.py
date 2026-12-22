import cv2
import os
import glob
from sklearn.utils import shuffle
import numpy as np
import scipy.io as sio
import random

WW1 = np.array([
      		[1.0,1.0,0.0,0.0,0.0,0.0,1.0,1.0,1.0,1.0,0.0,0.0,0.0,0.0,1.0,1.0],
            [1.0,1.0,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0],
      		[1.0,0.0,0.0,1.0,0.0,1.0,1.0,0.0,1.0,0.0,0.0,1.0,0.0,1.0,1.0,0.0], 
            [1.0,0.0,1.0,0.0,0.0,1.0,0.0,1.0,0.0,1.0,0.0,1.0,1.0,0.0,1.0,0.0]
               ])
WW1 = WW1*255.0

def load_train(train_path, image_sizeX,image_sizeY, classes):
    global image,dizi,KSayi, Kof
    images = []
    labels = []

    Buf2 = np.zeros((image_sizeX, image_sizeY, 3)).astype(np.float64)
    data = np.zeros((image_sizeX, image_sizeY, 1)).astype(np.uint8)

    print('Going to read training images')
    min_number = 100000000
    for fields in classes:
        path = os.path.join(train_path, fields, '*')
        files = glob.glob(path)
        if len(files) < min_number:
            min_number = len(files)
            
    for fields in classes:   
        index = classes.index(fields)
        print('Now going to read {} files (Index: {})'.format(fields, index))
        path = os.path.join(train_path, fields, '*')
        files = glob.glob(path)[:min_number]

        for fl in files:
#----------------------------------------------------------------------------
            image = cv2.imread(fl)
            image = cv2.resize(image, (image_sizeX, image_sizeY),0,0, cv2.INTER_LINEAR)

            data[:,:,0] = image[:,:,0]			# Single channel image
            Buf3        = data.astype(np.uint8)				# Gray Image
           
            images.append(Buf3.copy())
#----------------------------------------------------------------------------
            label = WW1[index,:]				#Walsh Vectors 
            labels.append(label.copy())
#----------------------------------------------------------------------------

    images = np.array(images)
    labels = np.array(labels)

    return images, labels


class DataSet(object):

  def __init__(self, images, labels):
    self._num_examples = images.shape[0]

    self._images = images
    self._labels = labels
    self._epochs_done = 0
    self._index_in_epoch = 0

  @property
  def images(self):
    return self._images

  @property
  def labels(self):
    return self._labels

  @property
  def num_examples(self):
    return self._num_examples

  @property
  def epochs_done(self):
    return self._epochs_done

  def next_batch(self, batch_size):
    """Return the next `batch_size` examples from this data set."""
    start = self._index_in_epoch
    self._index_in_epoch += batch_size

    if self._index_in_epoch > self._num_examples:
      # After each epoch we update this
      self._epochs_done += 1
      start = 0
      self._index_in_epoch = batch_size
      assert batch_size <= self._num_examples
    end = self._index_in_epoch

    return self._images[start:end], self._labels[start:end]


def read_train_sets(train_path, image_sizeX, image_sizeY, Tclasses, validation_size):
  class DataSets(object):
    pass
  data_sets = DataSets()

  images, labels = load_train(train_path, image_sizeX,image_sizeY, Tclasses)
  images, labels = shuffle(images, labels)  

  if isinstance(validation_size, float):
    validation_size = int(validation_size * images.shape[0])

  validation_images = images[:validation_size]
  validation_labels = labels[:validation_size]

  train_images = images[validation_size:]
  train_labels = labels[validation_size:]

  data_sets.train = DataSet(train_images, train_labels)
  data_sets.valid = DataSet(validation_images, validation_labels)

  return data_sets



