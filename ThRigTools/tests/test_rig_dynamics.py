# -*- coding:utf-8 -*-
"""Slice 13：動力學 ctrl／outliner 的行為契約（期望值為 2026-12-12 實測；UI 只收集參數）。"""
import os
import sys
import types
import unittest

import maya.cmds as cmds

import thRigToolsFiles.rig as rig
TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)
import rig_harness as h  # noqa: E402

ENUM = '------:------'


def _attrsF(*rows):
    return [(r[0], r[1], r[2], None if r[3] is None else [r[3]],
             None if r[4] is None else [r[4]], r[5], bool(r[6])) for r in rows]


CLOTH_ATTRS = _attrsF(
    ('isDynamic', 'long', 0, 0, 1, None, 1), ('collisions_', 'enum', 0, 0, 1, ENUM, 1), ('collide', 'long', 1, 0, 1, None, 0), ('selfCollide', 'long', 1, 0, 1, None, 0),
    ('thickness', 'double', 0.03, 0, None, None, 0), ('selfCollideWidthScale', 'double', 1.0, 0, None, None, 0), ('bounce', 'double', 0.0, 0, None, None, 0), ('friction', 'double', 0.1, 0, None, None, 0),
    ('stickiness', 'double', 0.0, 0, None, None, 0), ('dynamic_', 'enum', 0, 0, 1, ENUM, 1), ('stretchResistance', 'double', 150.0, 0, None, None, 0), ('compressionResistance', 'double', 10.0, 0, None, None, 0),
    ('bendResistance', 'double', 0.1, 0, None, None, 0), ('bendAngleDropoff', 'double', 0.298, 0, None, None, 0), ('shearResistance', 'double', 0.0, 0, None, None, 0), ('restitutionAngle', 'double', 720.0, 0, None, None, 0),
    ('restitutionTension', 'double', 1000.0, 0, None, None, 0), ('rigidity', 'double', 0.0, 0, None, None, 0), ('deformResistance', 'double', 0.0, 0, None, None, 0), ('inputMeshAttract', 'double', 0.0, 0, None, None, 0),
    ('inputAttractMethod', 'long', 0, 0, 1, None, 0), ('inputAttractDamp', 'double', 0.5, 0, None, None, 0), ('inputMotionDrag', 'double', 0.0, 0, None, None, 0), ('restLengthScale', 'double', 1.0, 0, None, None, 0),
    ('bendAngleScale', 'double', 1.0, None, None, None, 0), ('pointMass', 'double', 1.0, 0, None, None, 0), ('lift', 'double', 0.05, 0, None, None, 0), ('drag', 'double', 0.05, 0, None, None, 0),
    ('tangentialDrag', 'double', 0.0, 0, None, None, 0), ('damp', 'double', 0.0, 0, None, None, 0), ('stretchDamp', 'double', 5.0, 0, None, None, 0), ('scalingRelation', 'long', 1, 0, 2, None, 0),
)
HAIR_ATTRS = _attrsF(
    ('enable', 'long', 1, 0, 1, None, 1), ('collisions_', 'enum', 0, 0, 1, ENUM, 1), ('collide', 'long', 1, 0, 1, None, 0), ('selfCollide', 'long', 0, 0, 1, None, 0),
    ('collideWidthOffset', 'double', 1.0, 0, None, None, 0), ('selfCollideWidthScale', 'double', 1.0, 0, None, None, 0), ('bounce', 'double', 0.0, 0, None, None, 0), ('friction', 'double', 0.5, 0, None, None, 0),
    ('stickiness', 'double', 0.0, 0, None, None, 0), ('staticCling', 'double', 0.0, 0, None, None, 0), ('dynamic_', 'enum', 0, 0, 1, ENUM, 1), ('stretchResistance', 'double', 200.0, 0, None, None, 0),
    ('compressionResistance', 'double', 10.0, 0, None, None, 0), ('bendResistance', 'double', 0.0, 0, None, None, 0), ('twistResistance', 'double', 0.0, 0, None, None, 0), ('startCurveAttract_', 'enum', 0, 0, 1, ENUM, 1),
    ('startCurveAttract', 'double', 0.2, 0, None, None, 0), ('attractionDamp', 'double', 1.5, 0, None, None, 0), ('forces_', 'enum', 0, 0, 1, ENUM, 1), ('mass', 'double', 1.0, 0, None, None, 0),
    ('drag', 'double', 0.05, 0, None, None, 0), ('tangentialDrag', 'double', 0.1, 0, None, None, 0), ('motionDrag', 'double', 0.0, 0, None, None, 0), ('damp', 'double', 0.5, 0, None, None, 0),
    ('stretchDamp', 'double', 5.0, 0, None, None, 0), ('dynamicsWeight', 'double', 1.0, 0, 1, None, 0), ('turbulence_', 'enum', 0, 0, 1, ENUM, 1), ('turbulenceStrength', 'double', 0.0, 0, None, None, 0),
    ('turbulenceFrequency', 'double', 0.0, 0, None, None, 0), ('turbulenceSpeed', 'double', 0.0, 0, None, None, 0),
)
NUCLEUS_ATTRS = _attrsF(
    ('time_attributes', 'enum', 0, 0, 1, ENUM, 1), ('startFrame', 'double', 0.0, None, None, None, 1), ('scale_attributes', 'enum', 0, 0, 1, ENUM, 1), ('timeScale', 'double', 1.0, None, None, None, 0),
    ('spaceScale', 'double', 0.5, None, None, None, 0), ('gravity_and_wind', 'enum', 0, 0, 1, ENUM, 1), ('gravity', 'double', 9.8, None, None, None, 0), ('airDensity', 'double', 1.0, None, None, None, 0),
    ('windSpeed', 'double', 0.0, None, None, None, 0), ('windDirectionX', 'double', 1.0, None, None, None, 0), ('windDirectionY', 'double', 0.0, None, None, None, 0), ('windDirectionZ', 'double', 0.0, None, None, None, 0),
    ('windNoise', 'double', 0.0, None, None, None, 0), ('solver_attributes', 'enum', 0, 0, 1, ENUM, 1), ('subSteps', 'long', 3, None, None, None, 0), ('maxCollisionIterations', 'long', 4, None, None, None, 0),
)
ATTR_TABLES = {'cloth': CLOTH_ATTRS, 'hair': HAIR_ATTRS, 'nucleus': NUCLEUS_ATTRS}
KEYABLE = dict((t, [r[0] for r in rows if not r[6]]) for t, rows in ATTR_TABLES.items())
CHANNEL_BOX = dict((t, [r[0] for r in rows if r[6]]) for t, rows in ATTR_TABLES.items())
CTRL_COLOR = {'cloth': 15, 'hair': 10, 'nucleus': 23}


def _q(func, *args, **kwargs):
    try:
        return func(*args, **kwargs)
    except Exception:  # noqa: BLE001
        return None


def attrRowsF(obj):
    return [(name, _q(cmds.attributeQuery, name, node=obj, attributeType=True),
             _q(cmds.getAttr, obj + '.' + name),
             _q(cmds.attributeQuery, name, node=obj, minimum=True),
             _q(cmds.attributeQuery, name, node=obj, maximum=True),
             _q(cmds.attributeQuery, name, node=obj, listEnum=True))
            for name in cmds.listAttr(obj, userDefined=True) or []]

class DynCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()

    def assertAttrTableF(self, obj, expected):
        rows = attrRowsF(obj)
        self.assertEqual([r[0] for r in rows], [e[0] for e in expected])
        for got, exp in zip(rows, expected):
            self.assertEqual(got[1], exp[1], exp[0] + ' 型別')
            self.assertAlmostEqual(got[2], exp[2], places=6, msg=exp[0] + ' 預設值')
            self.assertEqual(got[3], exp[3], exp[0] + ' min')
            self.assertEqual(got[4], exp[4], exp[0] + ' max')
            self.assertEqual(got[5], [exp[5]] if exp[5] else None, exp[0] + ' enum')

    def connectF(self, obj, ctrl):
        rig.ThConnDynNode([obj, ctrl])
        return ctrl

    def assertDirectConnectionsF(self, obj, ctrl, attrList):
        for attr in attrList:
            if attr == 'restitutionAngle':
                continue
            self.assertEqual(cmds.listConnections(ctrl + '.' + attr, s=False, d=True, plugs=True),
                             [obj + '.' + attr], attr + ' ctrl→node')
            self.assertEqual(cmds.listConnections(obj + '.' + attr, s=True, d=False, plugs=True),
                             [ctrl + '.' + attr], attr + ' node←ctrl')

class TestCtrlAttributes(DynCase):
    def test_attribute_table_and_scaffold(self):
        for type_, table in ATTR_TABLES.items():
            with self.subTest(type=type_):
                h.dynCtrlF(type_, 3)
                obj = 'dyn_%s_ch_ctrl1' % type_
                self.assertAttrTableF(obj, table)
                self.assertEqual(cmds.listAttr(obj, k=True, userDefined=True), KEYABLE[type_])
                self.assertEqual(cmds.listAttr(obj, cb=True, userDefined=True), CHANNEL_BOX[type_])
                main = 'dyn_%s_main_ctrl' % type_
                grpChain = [main, 'dyn_%s_mainCtrl_grp' % type_]
                self.assertEqual(h.parentChainF(main), grpChain[1:])
                self.assertEqual(h.parentChainF(main + '_grp'), [])
                for i in (1, 2, 3):
                    grp = 'dyn_%s_ch_ctrl%d_grp' % (type_, i)
                    ctrl = 'dyn_%s_ch_ctrl%d' % (type_, i)
                    self.assertEqual(h.parentChainF(grp), grpChain)
                    self.assertEqual(cmds.getAttr(grp + '.t'), [(0.0, 0.0, 1.2 * (i - 1))])
                    for attr in ('tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'v'):
                        self.assertTrue(cmds.getAttr(ctrl + '.' + attr, lock=True), ctrl + '.' + attr)
                txGrp = 'dyn_%s_mainCtrl_tx_grp' % type_
                self.assertEqual((cmds.getAttr(txGrp + '.overrideEnabled'),
                                  cmds.getAttr(txGrp + '.overrideDisplayType')), (1, 2))
                self.assertEqual(h.parentChainF(txGrp), grpChain)
                self.assertTrue([n for n in h.childNamesF(txGrp)
                                 if n.startswith('dyn_%s_mainCtrl_tx' % type_)])
                before = h.snapshotNamesF()
                h.dynCtrlF(type_, 1)
                self.assertEqual(h.snapshotNamesF(), before, '重跑不重建')
                self.assertEqual(len(cmds.listAttr(ctrl, userDefined=True)), len(table))

class TestConnDynNode(DynCase):
    def test_ncloth_connections(self):
        mesh, nc = h.nClothF()
        meshShape = cmds.listRelatives(mesh, s=True)[0]
        h.dynCtrlF('cloth', 1)
        ctrl = self.connectF(nc, 'dyn_cloth_ch_ctrl1')
        self.assertDirectConnectionsF(nc, ctrl, rig.ThConnDynNode.attrList['nCloth'][0])
        self.assertEqual(cmds.listConnections(ctrl + '.restitutionAngle', s=False, d=True, plugs=True), ['unitConversion1.input'])
        self.assertEqual(cmds.listConnections(nc + '.restitutionAngle', s=True, d=False, plugs=True), ['unitConversion1.output'])
        cmds.setAttr(ctrl + '.thickness', 0.5)
        self.assertAlmostEqual(cmds.getAttr(nc + '.thickness'), 0.5)
        cmds.setAttr(ctrl + '.restitutionAngle', 45)
        self.assertAlmostEqual(cmds.getAttr(nc + '.restitutionAngle'), 45.0, places=4)
        self.assertEqual(cmds.listConnections(nc + '.inputMesh', s=True, d=False, plugs=True),
                         [meshShape + '.worldMesh'], '連接不應動到模型幾何')
        shape = cmds.listRelatives(ctrl, s=True)[0]
        self.assertEqual((cmds.ls(sl=True), cmds.getAttr(shape + '.overrideEnabled'),
                          cmds.getAttr(shape + '.overrideColor')),
                         ([ctrl], 1, CTRL_COLOR['cloth']))
        nc2 = cmds.createNode('nCloth', n='nc2')
        rig.ThConnDynNode([ctrl, nc2])  # ctrl 先選也要能分辨
        self.assertEqual(sorted(cmds.listConnections(
            ctrl + '.thickness', s=False, d=True, plugs=True)),
            sorted([nc + '.thickness', nc2 + '.thickness']))
    def test_hair_nucleus_and_transform(self):
        hs = cmds.createNode('hairSystem', n='hs')
        h.dynCtrlF('hair', 1)
        ctrl = self.connectF(hs, 'dyn_hair_ch_ctrl1')
        self.assertDirectConnectionsF(hs, ctrl, rig.ThConnDynNode.attrList['hairSystem'][0])
        curve = hs + '_simulationMethod'
        self.assertEqual((cmds.getAttr(ctrl + '.enable'), cmds.nodeType(curve)), (1, 'animCurveUU'))
        self.assertEqual(h.drivenKeyTimesValuesF(curve), ([0.0, 1.0], [0.0, 3.0]))
        self.assertEqual(cmds.ls(type='nucleus'), [], '沒有 nucleus 也能連接')
        h.newSceneF()
        nuT, nuS = h.nucleusF('nuT')
        hsT, hsS = h.hairSystemF('hsT')
        h.dynCtrlF('nucleus', 1)
        h.dynCtrlF('hair', 1)
        ctrl = self.connectF(nuS, 'dyn_nucleus_ch_ctrl1')
        self.assertDirectConnectionsF(nuS, ctrl, rig.ThConnDynNode.attrList['nucleus'][0])
        self.assertEqual(cmds.ls(type='nucleus'), [nuS], '連接不應順便建立 nucleus')
        self.connectF(hsT, 'dyn_hair_ch_ctrl1')
        self.assertEqual(cmds.listConnections('dyn_hair_ch_ctrl1.collide', s=False, d=True, plugs=True),
                         [hsS + '.collide'], '選到 transform 時要接到 shape')
    def test_error_paths_and_mixed(self):
        nc = cmds.createNode('nCloth', n='nc')
        hs = cmds.createNode('hairSystem', n='hs')
        mesh = cmds.polyCube(n='m')[0]
        h.dynCtrlF('cloth', 1)
        before = h.sceneSnapshotF()
        cases = {'empty': [], 'ctrl only': ['dyn_cloth_ch_ctrl1'],
                 'wrong type': ['dyn_cloth_ch_ctrl1', mesh],
                 'missing': ['ghost', 'dyn_cloth_ch_ctrl1'],
                 'mixed': [nc, hs, 'dyn_cloth_ch_ctrl1']}
        for label, objs in cases.items():
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    rig.ThConnDynNode(list(objs))
                self.assertEqual(h.sceneSnapshotF(), before, label + ' 不應改場景')
        self.assertIsNone(cmds.listConnections(nc + '.collide', s=True, d=False, plugs=True))
        self.assertIsNone(cmds.listConnections(hs + '.collide', s=True, d=False, plugs=True))

class TestDisplay(DynCase):
    def test_display_only_changes_solver_attribute(self):
        mesh, nc = h.nClothF()
        points = h.meshPointsF(mesh)
        for value in (1, 0):
            rig.ThUiToolBoxSolverDisplay.solverDisplayApplyF(None, 'nCloth', value)
            self.assertEqual((cmds.getAttr(nc + '.solverDisplay'),
                              cmds.getAttr(mesh + '.visibility')), (value, True))
            self.assertEqual(h.meshPointsF(mesh), points)
        rig.ThUiToolBoxSolverDisplay.solverDisplayApplyAllF(None, 'nCloth', 1)
        self.assertEqual([cmds.getAttr(n + '.solverDisplay') for n in cmds.ls(type='nCloth')], [1])
        rig.ThUiToolBoxSolverDisplay.solverDisplayApplyAllF(None, 'nCloth', 0)
        self.assertEqual([cmds.getAttr(n + '.solverDisplay') for n in cmds.ls(type='nCloth')], [0])
        self.assertEqual(h.meshPointsF(mesh), points)
        hs = cmds.createNode('hairSystem', n='hs')
        rig.ThUiToolBoxSolverDisplay.solverDisplayApplyF(None, 'hairSystem', 1)
        self.assertEqual(cmds.getAttr(hs + '.solverDisplay'), 1)

class TestOutliner(DynCase):
    def buildF(self):
        mesh, nc = h.nClothF('body')
        _nuT, nuS = h.nucleusF('nucleusT')
        hsT, _hsS = h.hairSystemF('hairT')
        extra = cmds.polyCube(n='extra')[0]
        cmds.select([mesh, nuS, hsT])
        rig.thDynOutlinerF(cmds.ls(sl=True), 'body')
        return nc, extra
    def test_groups_rename_and_parent(self):
        nc, extra = self.buildF()
        self.assertEqual(h.childNamesF('dyn'), ['body_dyn_grp'])
        self.assertEqual(h.childNamesF('body_dyn_grp'), ['body_dyn_mesh_grp', 'body_dyn_nucleus_grp', 'body_dyn_hairSystem_grp'])
        for name, grp in (('body_dyn_mesh1', 'body_dyn_mesh_grp'), ('body_dyn_nucleus1', 'body_dyn_nucleus_grp'), ('body_dyn_hairSystem1', 'body_dyn_hairSystem_grp')):
            self.assertEqual(h.parentChainF(name), [grp, 'body_dyn_grp', 'dyn'])
        self.assertTrue(cmds.objExists(nc), 'nCloth shape 還在')
        self.assertIn('body_dyn_mesh1Shape', cmds.listRelatives('body_dyn_mesh1', s=True) or [])
        self.assertEqual(h.parentChainF(extra), [], '沒選到的物件不動')
        self.assertEqual(cmds.ls(sl=True), ['body_dyn_hairSystem1'])
    def test_rename_false_rerun_and_empty(self):
        mesh = cmds.polyCube(n='m')[0]
        cmds.select([mesh])
        rig.thDynOutlinerF(cmds.ls(sl=True), 'lbl', rename=False)
        self.assertEqual((cmds.objExists('m'), h.parentChainF('m')),
                         (True, ['lbl_dyn_mesh_grp', 'lbl_dyn_grp', 'dyn']))
        cmds.select('m')
        rig.thDynOutlinerF(cmds.ls(sl=True), 'lbl', rename=False)
        self.assertEqual(h.parentChainF('m'), ['lbl_dyn_mesh_grp', 'lbl_dyn_grp', 'dyn'])
        cmds.select('m')
        rig.thDynOutlinerF(cmds.ls(sl=True), 'lbl', rename=True)
        self.assertEqual(h.parentChainF('lbl_dyn_mesh1'), ['lbl_dyn_mesh_grp', 'lbl_dyn_grp', 'dyn'])
        h.newSceneF()
        mesh = cmds.polyCube(n='m')[0]
        before = h.sceneSnapshotF()
        rig.thDynOutlinerF([], 'x')
        rig.thDynOutlinerF([mesh], '')
        self.assertEqual(h.sceneSnapshotF(), before)
        self.assertFalse(cmds.objExists('dyn'))
    def test_unknown_type_and_selection_button(self):
        joint = cmds.joint(n='j1')
        cmds.select([joint])
        rig.thDynOutlinerF(cmds.ls(sl=True), 'lbl')
        self.assertEqual(h.parentChainF('lbl_dyn_joint1'), ['lbl_dyn_other_grp', 'lbl_dyn_grp', 'dyn'])
        h.newSceneF()
        mesh, nc = h.nClothF('m')
        nClothCtrl = cmds.listRelatives(nc, parent=True, fullPath=True)[0]
        cmds.select(nClothCtrl)
        before = h.sceneSnapshotF()
        points = h.meshPointsF(mesh)
        rig.ThUiToolBoxDynCtrl.selTypApplyF(None, 'nCloth')
        self.assertEqual(h.namesF(cmds.ls(sl=True)),
                         h.namesF(cmds.listRelatives(nClothCtrl, ad=True, typ='nCloth', f=True)))
        self.assertEqual((h.sceneSnapshotF(), h.meshPointsF(mesh)), (before, points))
        cmds.select(mesh)
        rig.ThUiToolBoxDynCtrl.selTypApplyF(None, 'nCloth')
        self.assertEqual((cmds.ls(sl=True), h.sceneSnapshotF()), ([], before))

class TestUndo(DynCase):
    def test_actions_are_single_undo(self):
        h.assertUndoRestoresF(lambda: h.dynCtrlF('cloth', 2))
        self.assertFalse(cmds.objExists('dyn_cloth_main_ctrl'))
        nc = cmds.createNode('nCloth', n='nc')
        h.dynCtrlF('cloth', 1)
        h.assertUndoRestoresF(lambda: rig.ThConnDynNode([nc, 'dyn_cloth_ch_ctrl1']))
        self.assertIsNone(cmds.listConnections(nc + '.thickness', s=True, d=False, plugs=True))
        mesh = cmds.polyCube(n='m')[0]
        h.assertUndoRestoresF(lambda: rig.thDynOutlinerF([mesh], 'u'))
        self.assertEqual((cmds.objExists('m'), cmds.objExists('dyn')), (True, False))

class _LabelList(object):
    def __init__(self):
        self.items = []

    def clear(self):
        self.items = []

    def addItem(self, value):
        self.items.append(value)

class TestUiHandlers(DynCase):
    def test_handlers_only_forward_parameters(self):
        stub = types.SimpleNamespace(
            objTypeList=[['cloth', 'cloth'], ['hair', 'hair'], ['nucleus', 'nucleus']],
            objType=types.SimpleNamespace(isCheckedIdF=lambda: 1),
            fontComboBox=types.SimpleNamespace(currentFont=lambda: types.SimpleNamespace(family=lambda: h.DYN_CTRL_FONT)),
            quantity=types.SimpleNamespace(value=lambda: 2))
        rig.ThUiToolBoxDynCtrl.applyF(stub)
        self.assertEqual((cmds.objExists('dyn_hair_main_ctrl'), cmds.objExists('dyn_hair_ch_ctrl2'),
                          cmds.objExists('dyn_cloth_main_ctrl')), (True, True, False))
        nc = cmds.createNode('nCloth', n='nc')
        h.dynCtrlF('cloth', 1)
        cmds.select([nc, 'dyn_cloth_ch_ctrl1'])
        rig.ThUiToolBoxDynCtrl.connectApplyF(None)
        self.assertEqual(cmds.listConnections('dyn_cloth_ch_ctrl1.thickness', s=False, d=True, plugs=True), [nc + '.thickness'])
        mesh = cmds.polyCube(n='m')[0]
        cmds.select([mesh])
        labelList = _LabelList()
        stub = types.SimpleNamespace(addLebel=types.SimpleNamespace(text=lambda: 'body'),
                                     ifRename=types.SimpleNamespace(isChecked=lambda: False),
                                     labelList=labelList)
        stub.getSystemF = lambda: rig.ThUiToolBoxDynamicsOutliner.getSystemF(stub)
        rig.ThUiToolBoxDynamicsOutliner.applyF(stub)
        self.assertEqual((h.parentChainF('m'), labelList.items),
                         (['body_dyn_mesh_grp', 'body_dyn_grp', 'dyn'], ['body_dyn_grp']))
        before = h.sceneSnapshotF()
        item = types.SimpleNamespace(text=lambda: 'body_dyn_grp')
        text = []
        stub = types.SimpleNamespace(labelList=types.SimpleNamespace(selectedItems=lambda: [item]),
                                     addLebel=types.SimpleNamespace(setText=text.append))
        rig.ThUiToolBoxDynamicsOutliner.getLabelF(stub)
        self.assertEqual((text, h.sceneSnapshotF()), (['body'], before))


if __name__ == '__main__':
    unittest.main()
