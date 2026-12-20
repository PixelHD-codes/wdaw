package com.example.pixclient;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

/**
 * PixVault-2.3: Zwei vollstaendig getrennte Verschluesselungen fuer Pix Client v2.3.0 (Ghost Stealth Edition):
 * - PixVault-2.3-PREM  (832 Runden, S-Box #8, Rot 21, eigener Pepper)
 * - PixVault-2.3-ULTRA (960 Runden, S-Box #9, Rot 23, eigener Pepper)
 * Codes aus aelteren Versionen (v1.8 - v2.2) oder dem jeweils anderen Paket sind automatisch ungueltig.
 */
public final class PixVaultCrypto {
    public static final String BOUND_VERSION = "2.3.0";

    // --- PIXVAULT-2.3-PREM ---
    private static final int[] SBOX_PREM = {
        0x7, 0xA, 0x2, 0xD, 0x0, 0xF, 0x5, 0x9,
        0xE, 0x3, 0xC, 0x6, 0x1, 0x8, 0xB, 0x4
    };
    private static final byte[] OBF_PEPPER_PREM = {
        (byte) 0x21, (byte) 0x49, (byte) 0x5A, (byte) 0x13, (byte) 0x37, (byte) 0x4D, (byte) 0x5C, (byte) 0x1F,
        (byte) 0x24, (byte) 0x4B, (byte) 0x51, (byte) 0x08, (byte) 0x2E, (byte) 0x42, (byte) 0x19, (byte) 0x3A
    };
    private static final int XOR_MASK_PREM = 0x65;

    // --- PIXVAULT-2.3-ULTRA ---
    private static final int[] SBOX_ULTRA = {
        0xA, 0x5, 0xF, 0x2, 0x9, 0x0, 0xD, 0x6,
        0x1, 0xC, 0x4, 0xE, 0x8, 0x3, 0xB, 0x7
    };
    private static final byte[] OBF_PEPPER_ULTRA = {
        (byte) 0x57, (byte) 0x32, (byte) 0x29, (byte) 0x61, (byte) 0x4B, (byte) 0x38, (byte) 0x24, (byte) 0x7D,
        (byte) 0x52, (byte) 0x3F, (byte) 0x2E, (byte) 0x6A, (byte) 0x59, (byte) 0x31, (byte) 0x44, (byte) 0x27
    };
    private static final int XOR_MASK_ULTRA = 0x1E;

    private PixVaultCrypto() {}

    private static String recoverPepper(byte[] obf, int mask) {
        byte[] out = new byte[obf.length];
        for (int i = 0; i < obf.length; i++) {
            out[i] = (byte) ((obf[i] & 0xFF) ^ mask);
        }
        return new String(out, StandardCharsets.US_ASCII);
    }

    private static int subNibbles32(int x, int[] sbox) {
        int out = 0;
        for (int i = 0; i < 8; i++) {
            int nib = (x >>> (i * 4)) & 0xF;
            out |= (sbox[nib] << (i * 4));
        }
        return out;
    }

    private static byte[] feistelMix(byte[] stateBytes, int roundIdx, int[] sbox, int rcMul, int addMul, int rot) {
        int[] words = new int[8];
        for (int i = 0; i < 8; i++) {
            int off = i * 4;
            words[i] = ((stateBytes[off] & 0xFF) << 24)
                | ((stateBytes[off + 1] & 0xFF) << 16)
                | ((stateBytes[off + 2] & 0xFF) << 8)
                | (stateBytes[off + 3] & 0xFF);
        }

        int rc = rcMul * (roundIdx + 1);
        int addC = roundIdx * addMul;

        for (int i = 0; i < 8; i++) {
            int a = words[i];
            int b = words[(i + 1) % 8];
            int c = words[(i + 3) % 8];
            int f = subNibbles32(b ^ rc, sbox);
            f = f + Integer.rotateLeft(c, (i * 5 + 3) % 31);
            words[i] = Integer.rotateLeft(a ^ f, rot) + addC;
        }

        byte[] out = new byte[32];
        for (int i = 0; i < 8; i++) {
            int w = words[i];
            int off = i * 4;
            out[off]     = (byte) (w >>> 24);
            out[off + 1] = (byte) (w >>> 16);
            out[off + 2] = (byte) (w >>> 8);
            out[off + 3] = (byte) w;
        }
        return out;
    }

    private static String derive30Bit(
        String exactName, String seedPrefix, String finalTagStr,
        int[] sbox, byte[] obfPepper, int xorMask,
        int rcMul, int addMul, int rot, int rounds
    ) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            String seed = seedPrefix + exactName + "::" + recoverPepper(obfPepper, xorMask) + "::" + exactName.length();
            byte[] state = md.digest(seed.getBytes(StandardCharsets.UTF_8));
            byte[] verBytes = BOUND_VERSION.getBytes(StandardCharsets.UTF_8);
            byte[] finalTag = finalTagStr.getBytes(StandardCharsets.UTF_8);

            for (int r = 0; r < rounds; r++) {
                byte[] mixed = feistelMix(state, r, sbox, rcMul, addMul, rot);
                if ((r & 15) == 0) {
                    md.reset();
                    md.update(mixed);
                    md.update(verBytes);
                    md.update((byte) (r & 0xFF));
                    state = md.digest();
                } else {
                    state = mixed;
                }
            }

            md.reset();
            md.update(state);
            md.update(finalTag);
            md.update(verBytes);
            byte[] finalDigest = md.digest();

            int[] folded = new int[4];
            for (int i = 0; i < 32; i++) {
                folded[i % 4] ^= (finalDigest[i] & 0xFF);
            }

            StringBuilder bits = new StringBuilder(32);
            for (int i = 0; i < 4; i++) {
                String bin = Integer.toBinaryString(folded[i] & 0xFF);
                for (int pad = bin.length(); pad < 8; pad++) {
                    bits.append('0');
                }
                bits.append(bin);
            }
            return bits.substring(0, 30);
        } catch (Exception e) {
            return "";
        }
    }

    public static String derivePremiumCode(String exactMinecraftName) {
        return derive30Bit(
            exactMinecraftName,
            "PIXVAULT23::2.3.0::PREMIUM::",
            "::FINAL_P23::",
            SBOX_PREM, OBF_PEPPER_PREM, XOR_MASK_PREM,
            0x428A2F98, 0x71374491, 21, 832
        );
    }

    public static String deriveUltraCode(String exactMinecraftName) {
        return derive30Bit(
            exactMinecraftName,
            "PIXVAULT23::2.3.0::ULTRA::",
            "::FINAL_U23::",
            SBOX_ULTRA, OBF_PEPPER_ULTRA, XOR_MASK_ULTRA,
            0xB5C0FBCF, 0xE9B5DBA5, 23, 960
        );
    }

    public static String deriveLicenseFileToken(String exactMinecraftName, String tier) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            String code = "ULTRA".equals(tier) ? deriveUltraCode(exactMinecraftName) : derivePremiumCode(exactMinecraftName);
            String payload = "PIXVAULT23_TOKEN::" + BOUND_VERSION + "::" + tier + "::" + exactMinecraftName + "::" + code;
            byte[] digest = md.digest(payload.getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder(64);
            for (byte b : digest) {
                sb.append(String.format("%02x", b));
            }
            return BOUND_VERSION + ":" + tier + ":" + sb;
        } catch (Exception e) {
            return "";
        }
    }

    public static boolean constantTimeEquals(String a, String b) {
        if (a == null || b == null || a.length() != b.length()) return false;
        int diff = 0;
        for (int i = 0; i < a.length(); i++) {
            diff |= (a.charAt(i) ^ b.charAt(i));
        }
        return diff == 0;
    }
}
