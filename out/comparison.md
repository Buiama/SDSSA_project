## Identification
|  | sample_01 | sample_02 | sample_03 |
|---|---|---|---|
| package | pl.lidwin.letmespy | com.mspy.lite | com.lsdroid.cerberus |
| app name | LMS | mLite | Cerberus |
| version | 1.05 (5) | 1.4.2 (2017013112) | 2.3 (18) |
| min / target SDK | 8 / 20 | 15 / 25 | 8 / 14 |
| size (bytes) | 1075893 | 5163861 | 784549 |
| SHA-256 | 26deed22f8f2b611... | 2f3a354527bc832c... | 0a3f396289d0e43a... |
| signing v1/v2/v3 | Y/-/- | Y/Y/- | Y/-/- |
| dex files / native libs | 1 / 0 | 1 / 0 | 1 / 0 |

## Permission categories (number of permissions)
| category | sample_01 | sample_02 | sample_03 |
|---|---|---|---|
| calls_phone | 2 | 2 | 4 |
| camera | - | 1 | 1 |
| contacts_accounts | 2 | 1 | 1 |
| location | 2 | 1 | 2 |
| microphone | 1 | - | 1 |
| network | 1 | 2 | 4 |
| persistence_background | 2 | 2 | 2 |
| privileged_control | - | - | 1 |
| sms_mms | 2 | 1 | 3 |
| storage_media | 2 | - | 1 |

## Manifest indicators
| indicator | sample_01 | sample_02 | sample_03 |
|---|---|---|---|
| has_launcher_activity | yes | yes | yes |
| boot_receiver | yes | yes | yes |
| sms_received_receiver | yes | no | yes |
| call_state_or_outgoing_receiver | yes | no | yes |
| overlay_permission | no | no | yes |
| accessibility_service | no | no | no |
| notification_listener | no | no | no |
| device_admin_receiver | no | no | 1 |
| exported_components (effective, incl. default for intent-filters) | 4 | 16 | 8 |
| exported_components (explicit android:exported=true) | 2 | 11 | 0 |

## Other platform permissions (not in the categories above)
|  | sample_01 | sample_02 | sample_03 |
|---|---|---|---|
| permissions | - | VIBRATE, INSTALL_SHORTCUT, UNINSTALL_SHORTCUT, BILLING | CHANGE_NETWORK_STATE, MODIFY_AUDIO_SETTINGS, MODIFY_PHONE_STATE, VIBRATE, WRITE_SECURE_SETTINGS, WRITE_SETTINGS, BILLING |

## Components (count)
| type | sample_01 | sample_02 | sample_03 |
|---|---|---|---|
| activity | 7 | 26 | 19 |
| service | 1 | 14 | 5 |
| receiver | 4 | 11 | 8 |
| provider | 0 | 1 | 0 |

## Permission-set similarity (Jaccard)
| pair | similarity |
|---|---|
| sample_01 vs sample_02 | 0.33 |
| sample_01 vs sample_03 | 0.38 |
| sample_02 vs sample_03 | 0.38 |
